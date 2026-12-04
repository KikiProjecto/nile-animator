#!/usr/bin/env python3
"""Test the pinned Blenderwright add-on in a disposable background Blender."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time

from library import BASE, locate, sha


HOST = '''import sys, time, json
from pathlib import Path
sys.dont_write_bytecode = True
source, runtime = [Path(x) for x in sys.argv[sys.argv.index("--") + 1:]]
sys.path.insert(0, str(source))
import bpy, addon
from addon import server, thread_safety, dispatcher
addon.register()
try:
    assert not bpy.context.window_manager.blenderwright_allow_code_exec
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.render.resolution_x = 480
    scene.render.resolution_y = 360
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.render.fps = 24
    scene.frame_start, scene.frame_end = 1, 25
    server.start_server(port=0)
    (runtime / "ready.json").write_text(json.dumps({"port": server._server._port,
        "blender": bpy.app.version_string, "handlers": len(dispatcher.get_registered_commands())}))
    deadline = time.monotonic() + 240
    while not (runtime / "stop").exists() and time.monotonic() < deadline:
        thread_safety._process_queue()
        time.sleep(0.002)
finally:
    addon.unregister()
'''


def run(output, blender):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    registry = json.loads((BASE / 'registry.json').read_text())
    entry = next(x for x in registry['sources'] if x['repository'] == 'HoldMyBeer-gg/blenderwright')
    source = locate(entry['path'])
    manifest = source / 'SNAPSHOT.json'
    if sha(manifest) != entry['snapshot_sha256']:
        raise ValueError('Pinned source manifest changed')
    for row in json.loads(manifest.read_text())['files']:
        path = locate(row['path'], source)
        if not path.is_file() or path.stat().st_size != row['bytes'] or sha(path) != row['sha256']:
            raise ValueError('Pinned source bytes changed')
    spec = importlib.util.spec_from_file_location('nile_bridge_connection', source / 'src/blenderwright/connection.py')
    connection = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(connection)
    checks = []
    def checked(name, passed, detail=None):
        checks.append({'name': name, 'passed': bool(passed), 'detail': detail})
        if not passed:
            raise AssertionError(name)
    report = {'schema_version': 1, 'repository': entry['repository'], 'commit': entry['commit'],
              'scope': 'Signed addon socket and selected structured handlers; not MCP stdio/client registration',
              'checks': checks, 'raw_python_enabled': False, 'global_configuration_changed': False,
              'human_listening': False, 'visual_review': False}
    proc, client, port = None, None, None
    original_token_env = os.environ.get('BLENDERWRIGHT_TOKEN_FILE')
    started = time.monotonic()
    try:
        with tempfile.TemporaryDirectory(prefix='nile-bridge-', dir=output) as temporary:
            runtime = Path(temporary)
            bootstrap = runtime / 'host.py'
            bootstrap.write_text(HOST)
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1',
                       BLENDERWRIGHT_TOKEN_FILE=str(runtime / 'token'),
                       BLENDER_USER_CONFIG=str(runtime / 'config'),
                       BLENDER_USER_SCRIPTS=str(runtime / 'scripts'),
                       BLENDER_USER_DATAFILES=str(runtime / 'data'))
            os.environ['BLENDERWRIGHT_TOKEN_FILE'] = str(runtime / 'token')
            command = [blender, '--background', '--factory-startup', '--disable-autoexec',
                       '--python-exit-code', '1', '--python', str(bootstrap), '--', str(source), str(runtime)]
            with (output / 'blender.log').open('w') as log:
                proc = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT)
                try:
                    deadline = time.monotonic() + 45
                    ready = runtime / 'ready.json'
                    while not ready.exists():
                        if proc.poll() is not None or time.monotonic() > deadline:
                            raise RuntimeError('Background bridge did not start; inspect blender.log')
                        time.sleep(0.1)
                    state = json.loads(ready.read_text())
                    port = state['port']
                    report['runtime'] = state
                    checked('isolated_background_start', True)
                    actual_read = connection.read_token
                    connection.read_token = lambda *_: '0' * 64
                    wrong = connection.BlenderConnection(port=port, timeout=5)
                    try:
                        rejected = False
                        try:
                            wrong.connect()
                        except connection.BlenderAuthError:
                            rejected = True
                        checked('wrong_token_rejected', rejected)
                    finally:
                        wrong.disconnect()
                        connection.read_token = actual_read
                    client = connection.BlenderConnection(port=port, timeout=60)
                    client.connect()
                    checked('signed_handshake', client.is_connected)
                    def call(command_name, **params):
                        reply = client.send_command(command_name, params)
                        if reply.get('status') != 'ok':
                            raise RuntimeError(command_name + ': ' + str(reply.get('result')))
                        return reply['result']
                    raw = client.send_command('execute_code', {'code': 'print("must not execute")'})
                    checked('raw_python_rejected', raw.get('status') == 'error' and 'disabled' in str(raw.get('result')))
                    scene = call('get_scene_info')
                    checked('scene_inspection', scene['object_count'] == 3)
                    made = call('create_object', type='UV_SPHERE', name='NileProof', location=[-.6, 0, 2], scale=[.4, .4, .4])
                    checked('structured_mesh_creation', made['name'] == 'NileProof' and abs(made['dimensions'][2] - .8) < .001)
                    call('insert_keyframe', object_name='NileProof', data_path='location', frame=1, value=[-.6, 0, 2])
                    call('insert_keyframe', object_name='NileProof', data_path='location', frame=25, value=[.6, 0, 2])
                    call('set_frame', frame=13)
                    midpoint = call('get_object_info', name='NileProof')
                    checked('measured_keyframe_midpoint', abs(midpoint['location'][0]) < .001, midpoint['location'])
                    blend = output / 'proof.blend'
                    call('save_file', filepath=str(blend))
                    call('open_file', filepath=str(blend))
                    checked('saved_scene_reopened', blend.is_file() and call('get_object_info', name='NileProof')['name'] == 'NileProof')
                    raw_again = client.send_command('execute_code', {'code': 'print("must not execute")'})
                    checked('raw_python_still_off_after_load', raw_again.get('status') == 'error' and 'disabled' in str(raw_again.get('result')))
                    views = []
                    for frame in [1, 13, 25, 1]:
                        call('set_frame', frame=frame)
                        info = call('get_object_info', name='NileProof')
                        views.append({'frame': frame, 'location': info['location']})
                        png = output / f'proof-{frame:02d}.png'
                        if not png.exists():
                            call('render_image', filepath=str(png))
                            checked('render_frame_' + str(frame), png.is_file() and png.stat().st_size > 1000)
                    checked('reverse_seek_identity', views[0] == views[-1])
                    report['motion_samples'] = views
                    client.disconnect()
                    (runtime / 'stop').touch()
                    proc.wait(timeout=15)
                    checked('clean_process_exit', proc.returncode == 0)
                finally:
                    if client:
                        client.disconnect()
                    if proc.poll() is None:
                        proc.terminate()
                        try:
                            proc.wait(timeout=10)
                        except subprocess.TimeoutExpired:
                            proc.kill()
                            proc.wait(timeout=10)
            report['ephemeral_auth_and_config_removed'] = True
        if port is not None:
            probe = socket.socket()
            try:
                probe.settimeout(1)
                checked('endpoint_closed', probe.connect_ex(('127.0.0.1', port)) != 0)
            finally:
                probe.close()
        report['status'] = 'passed'
    except Exception as error:
        report['status'] = 'failed'
        report['error'] = str(error)
    finally:
        if original_token_env is None:
            os.environ.pop('BLENDERWRIGHT_TOKEN_FILE', None)
        else:
            os.environ['BLENDERWRIGHT_TOKEN_FILE'] = original_token_env
        report['elapsed_seconds'] = round(time.monotonic() - started, 2)
        report['files'] = [{'path': p.name, 'bytes': p.stat().st_size,
                            'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
                           for p in sorted(output.iterdir()) if p.is_file() and p.suffix in {'.blend', '.png'}]
        (output / 'result.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--blender', default=shutil.which('blender'))
    args = parser.parse_args()
    if not args.blender:
        parser.error('An existing Blender executable is required')
    result = run(args.output, args.blender)
    print(json.dumps(result, indent=2))
    sys.exit(result['status'] != 'passed')
