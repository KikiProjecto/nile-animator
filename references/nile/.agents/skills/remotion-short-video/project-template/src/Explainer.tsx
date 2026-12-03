import React from 'react';
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

const INK = '#111111';
const PAPER = '#F6F1E4';
const CARD = '#FFFDF7';
const ACCENT = '#E8442A';
const BLUE = '#1F5AD6';
const FONT = '"Comic Sans MS", "Ink Free", "DejaVu Sans", cursive';

const SHEET = { w: 800, h: 544, cols: 4, rows: 2 };
const CELL = { w: SHEET.w / SHEET.cols, h: SHEET.h / SHEET.rows };

const POSES = {
  run: [0, 0],
  think: [0, 1],
  talk: [0, 2],
  cheer: [0, 3],
  arms: [1, 0],
  hips: [1, 1],
  point: [1, 2],
  sit: [1, 3],
} as const;

type PoseName = keyof typeof POSES;

const Stickman: React.FC<{
  pose: PoseName;
  scale?: number;
  speaking?: boolean;
}> = ({ pose, scale = 2.4, speaking = true }) => {
  const frame = useCurrentFrame();
  const [row, col] = POSES[pose];
  const flap = speaking && Math.floor(frame / 8) % 2 === 1;
  const [r2, c2] = POSES.talk;
  const r = flap ? r2 : row;
  const c = flap ? c2 : col;
  const bob = speaking ? Math.sin(frame / 5) * 5 : 0;
  const tilt = speaking ? Math.sin(frame / 11) * 1.2 : 0;

  return (
    <div
      style={{
        width: CELL.w * scale,
        height: CELL.h * scale,
        overflow: 'hidden',
        position: 'relative',
        transform: `translateY(${bob}px) rotate(${tilt}deg)`,
      }}
    >
      <Img
        src={staticFile('stickman.png')}
        style={{
          position: 'absolute',
          width: SHEET.w * scale,
          height: SHEET.h * scale,
          left: -c * CELL.w * scale,
          top: -r * CELL.h * scale,
        }}
      />
    </div>
  );
};

const Waveform: React.FC<{ color?: string }> = ({ color = INK }) => {
  const frame = useCurrentFrame();
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 7, height: 44 }}>
      {new Array(7).fill(0).map((_, i) => (
        <div
          key={i}
          style={{
            width: 9,
            height: 10 + Math.abs(Math.sin(frame * 0.32 + i * 0.9)) * 34,
            background: color,
            borderRadius: 6,
          }}
        />
      ))}
    </div>
  );
};

const Bubble: React.FC<{ text: string; tone?: 'ink' | 'accent' }> = ({
  text,
  tone = 'ink',
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const shown = Math.min(text.length, Math.floor(frame / (fps / 26)));
  const pop = spring({ frame, fps, config: { damping: 16 } });

  return (
    <div
      style={{
        position: 'relative',
        background: CARD,
        border: `6px solid ${tone === 'accent' ? ACCENT : INK}`,
        borderRadius: 30,
        padding: '34px 40px 26px',
        boxShadow: `10px 10px 0 ${tone === 'accent' ? ACCENT : INK}`,
        transform: `scale(${0.94 + pop * 0.06})`,
        minHeight: 250,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
      }}
    >
      <div
        style={{
          fontFamily: FONT,
          fontSize: 62,
          lineHeight: 1.18,
          fontWeight: 700,
          color: tone === 'accent' ? ACCENT : INK,
          letterSpacing: -1,
        }}
      >
        {text.slice(0, shown)}
        <span style={{ opacity: shown < text.length ? 0.25 : 0 }}>|</span>
      </div>
      <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
        <Waveform color={tone === 'accent' ? ACCENT : INK} />
      </div>
    </div>
  );
};

const Card: React.FC<{
  children: React.ReactNode;
  delay?: number;
  style?: React.CSSProperties;
}> = ({ children, delay = 0, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - delay, fps, config: { damping: 15 } });
  return (
    <div
      style={{
        background: CARD,
        border: `5px solid ${INK}`,
        borderRadius: 20,
        boxShadow: `8px 8px 0 ${INK}`,
        padding: 22,
        opacity: interpolate(p, [0, 1], [0, 1]),
        transform: `translateY(${interpolate(p, [0, 1], [40, 0])}px) rotate(${style?.rotate ?? '-0.8deg'})`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

const Prop: React.FC<{ id: BeatId }> = ({ id }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (id === 'ask') {
    const typed = 'find 3 bakeries in Lisbon';
    const n = Math.min(typed.length, Math.floor(frame / 2.2));
    return (
      <Card style={{ rotate: '-1deg' }}>
        <div
          style={{
            fontFamily: FONT,
            fontSize: 34,
            color: '#8A8377',
            marginBottom: 10,
          }}
        >
          message
        </div>
        <div
          style={{
            fontFamily: FONT,
            fontSize: 48,
            color: INK,
            fontWeight: 700,
            borderBottom: `4px solid ${ACCENT}`,
            paddingBottom: 12,
            minHeight: 70,
          }}
        >
          {typed.slice(0, n)}
          <span style={{ opacity: Math.floor(frame / 8) % 2 ? 0 : 1 }}>|</span>
        </div>
      </Card>
    );
  }

  if (id === 'tools') {
    const tools = ['search', 'browser', 'files', 'database'];
    return (
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 18 }}>
        {tools.map((t, i) => {
          const p = spring({
            frame: frame - 8 - i * 7,
            fps,
            config: { damping: 13 },
          });
          return (
            <div
              key={t}
              style={{
                fontFamily: FONT,
                fontSize: 40,
                fontWeight: 700,
                padding: '14px 26px',
                background: CARD,
                border: `5px solid ${INK}`,
                borderRadius: 999,
                boxShadow: `6px 6px 0 ${i === 1 ? BLUE : INK}`,
                opacity: p,
                transform: `translateY(${interpolate(p, [0, 1], [30, 0])}px) scale(${interpolate(p, [0, 1], [0.8, 1])})`,
                color: i === 1 ? BLUE : INK,
              }}
            >
              {t} ✓
            </div>
          );
        })}
      </div>
    );
  }

  if (id === 'browser') {
    const rows = [0, 1, 2];
    const cursorX = interpolate(frame % 90, [0, 45, 90], [120, 620, 120]);
    return (
      <Card style={{ rotate: '0.6deg', padding: 18 }}>
        <div style={{ display: 'flex', gap: 9, marginBottom: 14 }}>
          {[ACCENT, '#F2B33D', '#3F9D5A'].map((c) => (
            <div
              key={c}
              style={{ width: 18, height: 18, borderRadius: 9, background: c }}
            />
          ))}
          <div
            style={{
              marginLeft: 14,
              flex: 1,
              fontFamily: FONT,
              fontSize: 26,
              color: '#6B6458',
              border: `3px solid ${INK}`,
              borderRadius: 999,
              padding: '2px 16px',
            }}
          >
            openbot.site
          </div>
        </div>
        {rows.map((i) => (
          <div
            key={i}
            style={{
              height: 26,
              marginBottom: 12,
              width: `${86 - i * 14}%`,
              background: i === 1 ? '#CFE0FF' : '#EDE7D8',
              borderRadius: 8,
              border: `3px solid ${INK}`,
            }}
          />
        ))}
        <div
          style={{
            position: 'absolute',
            left: cursorX,
            bottom: 26,
            width: 0,
            height: 0,
            borderLeft: '14px solid transparent',
            borderRight: '14px solid transparent',
            borderBottom: `26px solid ${ACCENT}`,
            transform: 'rotate(-20deg)',
          }}
        />
      </Card>
    );
  }

  if (id === 'data') {
    const rows = [
      ['name', 'site', 'city'],
      ['Padaria A', 'yes', 'Lisbon'],
      ['Forno B', 'no', 'Lisbon'],
      ['Casa C', 'yes', 'Lisbon'],
    ];
    return (
      <Card style={{ rotate: '-0.6deg' }}>
        <div
          style={{
            fontFamily: FONT,
            fontSize: 30,
            color: '#8A8377',
            marginBottom: 8,
          }}
        >
          table · bakeries
        </div>
        {rows.map((row, i) => {
          const p = spring({
            frame: frame - 6 - i * 8,
            fps,
            config: { damping: 16 },
          });
          return (
            <div
              key={i}
              style={{
                display: 'grid',
                gridTemplateColumns: '1.2fr 1fr 1fr',
                gap: 10,
                fontFamily: FONT,
                fontSize: i === 0 ? 30 : 32,
                fontWeight: i === 0 ? 700 : 400,
                color: i === 0 ? '#6B6458' : INK,
                borderBottom: `3px solid ${i === 0 ? INK : '#DCD3C0'}`,
                padding: '7px 0',
                opacity: p,
                transform: `translateX(${interpolate(p, [0, 1], [-30, 0])}px)`,
              }}
            >
              {row.map((cell) => (
                <div key={cell}>{cell}</div>
              ))}
            </div>
          );
        })}
      </Card>
    );
  }

  if (id === 'skill') {
    return (
      <div style={{ display: 'flex', gap: 18 }}>
        <Card style={{ rotate: '-1.2deg', flex: 1 }}>
          <div
            style={{
              fontFamily: FONT,
              fontSize: 36,
              fontWeight: 700,
              marginBottom: 10,
            }}
          >
            SKILL.md
          </div>
          {[80, 96, 70].map((w, i) => (
            <div
              key={i}
              style={{
                height: 14,
                width: `${w}%`,
                background: '#EDE7D8',
                border: `2px solid ${INK}`,
                borderRadius: 6,
                marginBottom: 10,
              }}
            />
          ))}
        </Card>
        <Card delay={14} style={{ rotate: '1.4deg', width: 300 }}>
          <div
            style={{
              fontFamily: FONT,
              fontSize: 34,
              fontWeight: 700,
              color: '#3F9D5A',
            }}
          >
            saved ✓
          </div>
          <div
            style={{
              fontFamily: FONT,
              fontSize: 30,
              color: '#6B6458',
              marginTop: 8,
            }}
          >
            reusable next time
          </div>
        </Card>
      </div>
    );
  }

  if (id === 'result') {
    return (
      <Card style={{ rotate: '0.5deg', display: 'flex', gap: 26 }}>
        <div
          style={{
            width: 96,
            height: 96,
            borderRadius: 48,
            background: '#3F9D5A',
            color: 'white',
            fontSize: 58,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: FONT,
            flexShrink: 0,
          }}
        >
          ✓
        </div>
        <div>
          <div style={{ fontFamily: FONT, fontSize: 44, fontWeight: 700 }}>
            3 bakeries
          </div>
          <div style={{ fontFamily: FONT, fontSize: 36, color: '#6B6458' }}>
            2 have a website · 1 does not
          </div>
        </div>
      </Card>
    );
  }

  if (id === 'intro') {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        {['you ask', 'it acts', 'you get it'].map((step, i) => {
          const p = spring({
            frame: frame - 10 - i * 10,
            fps,
            config: { damping: 14 },
          });
          return (
            <div
              key={step}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 16,
                fontFamily: FONT,
                fontSize: 42,
                fontWeight: 700,
                opacity: p,
                transform: `translateX(${interpolate(p, [0, 1], [-40, 0])}px)`,
              }}
            >
              <span
                style={{
                  width: 44,
                  height: 44,
                  borderRadius: 22,
                  background: i === 1 ? ACCENT : INK,
                  color: PAPER,
                  fontSize: 26,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                {i + 1}
              </span>
              {step}
            </div>
          );
        })}
      </div>
    );
  }

  if (id === 'outro') {
    return (
      <Card style={{ rotate: '-0.4deg', textAlign: 'center' }}>
        <div style={{ fontFamily: FONT, fontSize: 62, fontWeight: 700 }}>
          openbot.site
        </div>
        <div style={{ fontFamily: FONT, fontSize: 34, color: '#6B6458' }}>
          no setup · no code
        </div>
      </Card>
    );
  }

  return null;
};

type BeatId =
  | 'intro'
  | 'ask'
  | 'tools'
  | 'browser'
  | 'data'
  | 'skill'
  | 'result'
  | 'outro';

const BEATS: {
  id: BeatId;
  end: number;
  line: string;
  pose: PoseName;
  label: string;
}[] = [
  { id: 'intro', end: 0.09, line: 'This is OpenBot.', pose: 'cheer', label: 'hello' },
  { id: 'ask', end: 0.22, line: 'You ask in plain words.', pose: 'point', label: 'ask' },
  { id: 'tools', end: 0.355, line: 'An agent picks the right tools.', pose: 'think', label: 'tools' },
  { id: 'browser', end: 0.51, line: 'It drives a real browser.', pose: 'talk', label: 'act' },
  { id: 'data', end: 0.65, line: 'It remembers in a shared database.', pose: 'hips', label: 'store' },
  { id: 'skill', end: 0.755, line: 'Repeat work becomes a skill.', pose: 'think', label: 'reuse' },
  { id: 'result', end: 0.87, line: 'Then it hands you the answer.', pose: 'cheer', label: 'answer' },
  { id: 'outro', end: 1, line: 'Ask once. It handles the rest.', pose: 'arms', label: 'done' },
];

export const Explainer: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const progress = frame / durationInFrames;

  const index = BEATS.findIndex((b) => progress < b.end);
  const beatIndex = index === -1 ? BEATS.length - 1 : index;
  const beat = BEATS[beatIndex];
  const start = beatIndex === 0 ? 0 : BEATS[beatIndex - 1].end;
  const beatFrame = frame - Math.round(start * durationInFrames);

  const enter = spring({ frame: beatFrame, fps, config: { damping: 18 } });
  const isOutro = beat.id === 'outro';

  return (
    <AbsoluteFill style={{ background: PAPER, fontFamily: FONT }}>
      <AbsoluteFill style={{ border: `10px solid ${INK}`, margin: 26 }} />

      <div
        style={{
          position: 'absolute',
          top: 56,
          left: 64,
          right: 64,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}
      >
        <div style={{ fontSize: 32, fontWeight: 700, letterSpacing: 3 }}>
          OPENBOT
        </div>
        <div style={{ fontSize: 28, color: '#8A8377', letterSpacing: 1 }}>
          {String(beatIndex + 1).padStart(2, '0')} / {String(BEATS.length).padStart(2, '0')}
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 118,
          left: 64,
          right: 64,
          height: 8,
          background: '#E4DCCA',
          borderRadius: 4,
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            width: `${progress * 100}%`,
            height: '100%',
            background: ACCENT,
          }}
        />
      </div>

      <div
        style={{
          position: 'absolute',
          top: 172,
          left: 56,
          right: 56,
        }}
      >
        <Bubble text={beat.line} tone={isOutro ? 'accent' : 'ink'} />
      </div>

      <div
        style={{
          position: 'absolute',
          top: 452,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          transform: `scale(${interpolate(enter, [0, 1], [0.97, 1])})`,
          transformOrigin: '50% 100%',
        }}
      >
        <Stickman pose={beat.pose} scale={2.8} />
      </div>

      <div
        style={{
          position: 'absolute',
          top: 1245,
          left: 90,
          right: 90,
        }}
      >
        <Prop id={beat.id} />
      </div>

      <div
        style={{
          position: 'absolute',
          bottom: 62,
          left: 64,
          right: 64,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}
      >
        <div style={{ fontSize: 30, color: '#6B6458' }}>{beat.label}</div>
        <div style={{ display: 'flex', gap: 12 }}>
          {BEATS.map((b, i) => (
            <div
              key={b.id}
              style={{
                width: i === beatIndex ? 46 : 16,
                height: 16,
                borderRadius: 8,
                background: i === beatIndex ? INK : '#D8CFBC',
              }}
            />
          ))}
        </div>
        <div style={{ fontSize: 30, color: '#6B6458' }}>
          {Math.floor(frame / fps)}s
        </div>
      </div>
    </AbsoluteFill>
  );
};
