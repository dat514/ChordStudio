// Circle of fifths data from the supplied FL Pitch Calculator.
const CIRCLE_KEYS = [
      { major: 'C',  minor: 'Am',  sig: 'Không dấu hóa',         minorName: 'A minor',  majorNotes: ['C','D','E','F','G','A','B'],       minorNotes: ['A','B','C','D','E','F','G'] },
      { major: 'G',  minor: 'Em',  sig: '1 dấu thăng (F#)',      minorName: 'E minor',  majorNotes: ['G','A','B','C','D','E','F#'],      minorNotes: ['E','F#','G','A','B','C','D'] },
      { major: 'D',  minor: 'Bm',  sig: '2 dấu thăng (F#, C#)',  minorName: 'B minor',  majorNotes: ['D','E','F#','G','A','B','C#'],     minorNotes: ['B','C#','D','E','F#','G','A'] },
      { major: 'A',  minor: 'F#m', sig: '3 dấu thăng (F#, C#, G#)', minorName: 'F# minor', majorNotes: ['A','B','C#','D','E','F#','G#'],  minorNotes: ['F#','G#','A','B','C#','D','E'] },
      { major: 'E',  minor: 'C#m', sig: '4 dấu thăng (F#, C#, G#, D#)', minorName: 'C# minor', majorNotes: ['E','F#','G#','A','B','C#','D#'], minorNotes: ['C#','D#','E','F#','G#','A','B'] },
      { major: 'B',  minor: 'G#m', sig: '5 dấu thăng (F#, C#, G#, D#, A#)', minorName: 'G# minor', majorNotes: ['B','C#','D#','E','F#','G#','A#'], minorNotes: ['G#','A#','B','C#','D#','E','F#'] },
      { major: 'F#', minor: 'D#m', sig: '6 dấu thăng (F#, C#, G#, D#, A#, E#)', minorName: 'D# minor', majorNotes: ['F#','G#','A#','B','C#','D#','E#'], minorNotes: ['D#','E#','F#','G#','A#','B','C#'] },
      { major: 'Db', minor: 'Bbm', sig: '5 dấu giáng (Bb, Eb, Ab, Db, Gb)', minorName: 'Bb minor', majorNotes: ['Db','Eb','F','Gb','Ab','Bb','C'], minorNotes: ['Bb','C','Db','Eb','F','Gb','Ab'] },
      { major: 'Ab', minor: 'Fm',  sig: '4 dấu giáng (Bb, Eb, Ab, Db)', minorName: 'F minor',  majorNotes: ['Ab','Bb','C','Db','Eb','F','G'], minorNotes: ['F','G','Ab','Bb','C','Db','Eb'] },
      { major: 'Eb', minor: 'Cm',  sig: '3 dấu giáng (Bb, Eb, Ab)', minorName: 'C minor',  majorNotes: ['Eb','F','G','Ab','Bb','C','D'], minorNotes: ['C','D','Eb','F','G','Ab','Bb'] },
      { major: 'Bb', minor: 'Gm',  sig: '2 dấu giáng (Bb, Eb)', minorName: 'G minor',  majorNotes: ['Bb','C','D','Eb','F','G','A'], minorNotes: ['G','A','Bb','C','D','Eb','F'] },
      { major: 'F',  minor: 'Dm',  sig: '1 dấu giáng (Bb)', minorName: 'D minor',  majorNotes: ['F','G','A','Bb','C','D','E'], minorNotes: ['D','E','F','G','A','Bb','C'] }
    ];
