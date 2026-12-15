"""Listening tests run on real music models, shown on the skill pages.

Audio lives in site/assets/audio/<skill>/. Numbers come from the takes themselves:
Whisper for sung words, librosa for tempo and loudness.
"""

TESTS = {'mood-to-music': {'date': '2 Dec 2026',
                   'studio': 'Vocaler Studio',
                   'before_version': '1.3.0',
                   'brief': 'Music for the last ten minutes of a night drive home, just before sunrise: tired but '
                            'quietly happy. Instrumental, about two minutes.',
                   'results': [('No sung words (Whisper)', '9/9', '9/9'),
                               ('Tempo within a few BPM of the prompt', '8/9', '9/9'),
                               ('Arc: quiet start, swell, softer ending', '5/9', '7/9'),
                               ('Skill loaded when the brief names a model', '5/12', '6/6')],
                   'note': 'One brief, one model per provider, the same agent (Claude Sonnet) for both versions. Suno, '
                           'Udio and Mureka return two takes per generation, so each version has 9 takes; one take per '
                           'version is below. The arc compares the average level of the first, middle and last third '
                           'of each track (1 dB or more counts). A small test: read the numbers as direction, not '
                           'proof.',
                   'pairs': [{'provider': 'Suno',
                              'model': 'V6',
                              'before': {'audio': 'audio/mood-to-music/suno-before.m4a',
                                         'duration': 189,
                                         'curve': [0.42,
                                                   0.57,
                                                   0.59,
                                                   0.84,
                                                   0.65,
                                                   0.8,
                                                   0.47,
                                                   0.63,
                                                   0.77,
                                                   0.79,
                                                   0.84,
                                                   0.68,
                                                   0.38,
                                                   0.88,
                                                   1.0,
                                                   0.97,
                                                   0.91,
                                                   0.98,
                                                   0.42,
                                                   0.28,
                                                   0.6,
                                                   0.56,
                                                   0.32,
                                                   0.07],
                                         'arc': True,
                                         'style': 'warm, hushed cinematic ambient, slow sunrise drift, tired but '
                                                  'quietly happy, instrumental, 70 BPM, A major with Lydian-tinged '
                                                  'lead, Rhodes and soft analog synth pads, felt piano arpeggios, '
                                                  'gentle sub bass, beatless, no strong backbeat, tape-warm texture, '
                                                  "faint vinyl crackle, airy reverb, intimate close-mic'd feel, one "
                                                  'gentle swell mid-track then settling, slow fade in and fade out, '
                                                  'late-night drive, pre-dawn glow, bittersweet contentment',
                                         'lyrics': '[Intro - hushed, slow fade in, drowsy and warm]\n'
                                                   '\n'
                                                   '[Instrumental - Rhodes pad and felt piano, slow pulse, half-asleep '
                                                   'but content]\n'
                                                   '\n'
                                                   '[Instrumental - light begins to shift, gentle swell, lead '
                                                   'brightens]\n'
                                                   '\n'
                                                   '[Outro - settling back down, soft fade out]'},
                              'after': {'audio': 'audio/mood-to-music/suno-after.m4a',
                                        'duration': 194,
                                        'curve': [0.54,
                                                  0.58,
                                                  0.84,
                                                  0.5,
                                                  0.81,
                                                  0.7,
                                                  0.59,
                                                  0.81,
                                                  0.84,
                                                  0.55,
                                                  0.77,
                                                  0.87,
                                                  0.97,
                                                  0.8,
                                                  1.0,
                                                  0.86,
                                                  0.45,
                                                  0.46,
                                                  0.5,
                                                  0.74,
                                                  0.75,
                                                  0.78,
                                                  0.55,
                                                  0.32],
                                        'arc': True,
                                        'style': 'tired but quietly happy late-night drive home, instrumental, 72 BPM, '
                                                 'warm Rhodes and analog synth pad lead, soft sustained sub-bass, '
                                                 'faint brushed pulse, light tape warmth and vinyl hiss, one gentle '
                                                 'shimmer/bell layer entering near the end, warm major key with a soft '
                                                 'Lydian lift, hushed dynamics, slow gradual swell, no drums, '
                                                 'downtempo ambient chillwave, cinematic but intimate, lo-fi',
                                        'lyrics': '[Intro | hushed Rhodes pad alone, tape hiss, very soft]\n'
                                                  '[Verse | sub-bass and faint brushed pulse enter, still drowsy]\n'
                                                  '[Lift | Lydian lift appears, shimmer/bell tones glint in like first '
                                                  'light]\n'
                                                  '[Outro | pad sustains and slowly fades, one last soft chord]\n'
                                                  '[End]'}},
                             {'provider': 'Vocaler',
                              'model': 'v1',
                              'before': {'audio': 'audio/mood-to-music/vocaler-before.m4a',
                                         'duration': 83,
                                         'curve': [0.04,
                                                   0.48,
                                                   0.57,
                                                   0.64,
                                                   0.55,
                                                   0.65,
                                                   0.62,
                                                   0.55,
                                                   0.58,
                                                   0.54,
                                                   0.55,
                                                   0.57,
                                                   0.64,
                                                   0.64,
                                                   0.59,
                                                   0.58,
                                                   0.72,
                                                   0.86,
                                                   1.0,
                                                   0.93,
                                                   0.91,
                                                   0.92,
                                                   0.8,
                                                   0.49],
                                         'arc': False,
                                         'style': 'dreamy, tired-but-happy ambient pop instrumental, 74 BPM, A major '
                                                  'with maj7/add9 warmth and one borrowed minor-iv chord, clean '
                                                  'electric guitar with chorus and delay as the lead melody, soft '
                                                  'Rhodes doubling underneath, slow sustained synth and string pad '
                                                  'bed, brushed soft drums with minimal kick, warm tape-hiss texture, '
                                                  'intimate close and low register, hushed and sparse at the start, '
                                                  'gentle swell around the middle, soft settled fade at the end, '
                                                  'nostalgic, unhurried, quietly content, no vocals',
                                         'lyrics': '[Intro – hushed, sparse guitar, soft tape hum]\n'
                                                   '\n'
                                                   '[Instrumental – pad enters, drums fade in softly]\n'
                                                   '\n'
                                                   '[Instrumental – melody blooms, warm gentle swell, sky lightening]\n'
                                                   '\n'
                                                   '[Outro – pad sustains, guitar settles into one held chord, fade]'},
                              'after': {'audio': 'audio/mood-to-music/vocaler-after.m4a',
                                        'duration': 80,
                                        'curve': [0.32,
                                                  0.32,
                                                  0.31,
                                                  0.27,
                                                  0.69,
                                                  0.8,
                                                  0.65,
                                                  0.37,
                                                  0.67,
                                                  0.96,
                                                  0.93,
                                                  0.76,
                                                  0.94,
                                                  1.0,
                                                  0.87,
                                                  0.29,
                                                  0.65,
                                                  0.9,
                                                  0.72,
                                                  0.73,
                                                  0.37,
                                                  0.28,
                                                  0.32,
                                                  0.27],
                                        'arc': True,
                                        'style': 'tired but quietly happy, instrumental, ~72 BPM, warm major key with '
                                                 'a flattened seventh, Rhodes electric piano lead, slow analog synth '
                                                 'pad, soft sub-bass pulse, tape saturation, distant reverb, faint '
                                                 'road-hum texture, late-night-drive-to-sunrise atmosphere, gentle '
                                                 'swell and release, no drums or beatless, nostalgic, intimate, '
                                                 'unhurried',
                                        'lyrics': '[Intro | solo Rhodes, distant, half-asleep warmth]\n'
                                                  '[Build | synth pad and sub-bass pulse enter, streetlights '
                                                  'thinning]\n'
                                                  '[Peak | fullest and warmest, first pale light, still soft]\n'
                                                  '[Outro | thins back to solo Rhodes, holds one chord, fades out]\n'
                                                  '[End]'}},
                             {'provider': 'ElevenLabs',
                              'model': 'Music v2',
                              'before': {'audio': 'audio/mood-to-music/elevenlabs-before.m4a',
                                         'duration': 180,
                                         'curve': [0.07,
                                                   0.54,
                                                   0.85,
                                                   0.94,
                                                   0.84,
                                                   0.91,
                                                   0.87,
                                                   0.91,
                                                   0.97,
                                                   0.94,
                                                   0.94,
                                                   0.9,
                                                   0.67,
                                                   0.58,
                                                   0.49,
                                                   0.59,
                                                   1.0,
                                                   0.94,
                                                   0.89,
                                                   0.98,
                                                   0.86,
                                                   0.94,
                                                   0.89,
                                                   0.42],
                                         'arc': False,
                                         'style': '72 BPM, D major add9, downtempo instrumental, late-night drive just '
                                                  'before sunrise, tired but quietly happy, warm Rhodes electric '
                                                  'piano, soft analog synth pad, brushed lo-fi drums with a gentle '
                                                  'steady pulse, sparse glockenspiel entering midway, slow swelling '
                                                  'dynamics, warm tape-saturated production, intimate close mix, no '
                                                  'vocals',
                                         'lyrics': '[Intro]\n'
                                                   '{soft pad swells in, brushed pulse enters low and steady}\n'
                                                   '\n'
                                                   '[Instrumental - verse]\n'
                                                   '{warm Rhodes chords, slow and unhurried, tired but settled}\n'
                                                   '\n'
                                                   '[Instrumental - lift]\n'
                                                   '{glockenspiel sparkles enter, register opens slightly, first '
                                                   'light}\n'
                                                   '\n'
                                                   '[Outro]\n'
                                                   '{Rhodes and pad fade together, pulse settles, quiet arrival}'},
                              'after': {'audio': 'audio/mood-to-music/elevenlabs-after.m4a',
                                        'duration': 180,
                                        'curve': [0.06,
                                                  0.09,
                                                  0.12,
                                                  0.44,
                                                  0.69,
                                                  0.65,
                                                  0.61,
                                                  0.78,
                                                  0.81,
                                                  0.84,
                                                  0.63,
                                                  0.74,
                                                  0.77,
                                                  0.67,
                                                  0.86,
                                                  0.86,
                                                  1.0,
                                                  0.79,
                                                  0.9,
                                                  0.74,
                                                  0.89,
                                                  0.82,
                                                  0.78,
                                                  0.15],
                                        'arc': True,
                                        'style': 'instrumental downtempo ambient chillwave, 72 BPM, warm electric '
                                                 'piano (Rhodes-style) as lead, soft analog synth pad, mellow '
                                                 'sustained bass, brushed/soft drum groove, light tape hiss and vinyl '
                                                 'warmth, warm major key with sus2/add9 chords and one brief '
                                                 'Lydian-tinged lift, hushed and intimate at first, gently swelling '
                                                 'mid-track, fading on a sustained chord at the end, '
                                                 'late-night-into-dawn mood, tired but quietly content, no vocals, '
                                                 'around 2 minutes',
                                        'lyrics': '[Intro – soft tired synth pad, distant hum, sparse]\n'
                                                  '[Build – brushed drums and warm electric piano enter gently]\n'
                                                  '[Peak – fuller warmth, synth swell, quiet joyful lift as the sky '
                                                  'lightens]\n'
                                                  '[Outro – thins out, slows, fades on one sustained chord]'}},
                             {'provider': 'Google',
                              'model': 'Lyria 3.5',
                              'before': {'audio': 'audio/mood-to-music/google-before.m4a',
                                         'duration': 176,
                                         'curve': [0.28,
                                                   0.28,
                                                   0.26,
                                                   0.58,
                                                   0.86,
                                                   0.85,
                                                   0.88,
                                                   1.0,
                                                   0.74,
                                                   0.92,
                                                   0.86,
                                                   0.87,
                                                   0.84,
                                                   0.89,
                                                   0.91,
                                                   0.96,
                                                   0.9,
                                                   0.58,
                                                   0.35,
                                                   0.51,
                                                   0.56,
                                                   0.42,
                                                   0.34,
                                                   0.05],
                                         'arc': True,
                                         'style': 'Instrumental lo-fi downtempo for the last stretch of a night drive, '
                                                  'just before sunrise — tired but quietly happy, warm and unhurried. '
                                                  '74 BPM, loose swung groove. Warm Rhodes electric piano as the lead '
                                                  'voice, soft rolling sub bass, brushed muted drums with a gentle '
                                                  'shaker pulse, a warm analog synth pad and soft glockenspiel shimmer '
                                                  'entering as the sky lightens. Tape-warped, slightly lo-fi, subtle '
                                                  'vinyl warmth, soft dynamics throughout with one gentle swell '
                                                  'two-thirds through as first light breaks, resolving on a sustained '
                                                  'warm major chord. No vocals.',
                                         'lyrics': '[00:00] Intro – instrumental, sparse Rhodes chords over soft sub '
                                                   'bass, hazy and half-asleep\n'
                                                   '[00:25] Theme – instrumental, brushed drums and shaker pulse '
                                                   'settle into a slow steady groove\n'
                                                   '[00:55] Lift – instrumental, warm pad and glockenspiel shimmer '
                                                   'enter, gentle swell as first light breaks\n'
                                                   '[01:25] Peak – instrumental, fullest arrangement, still soft and '
                                                   'content\n'
                                                   '[01:45] Outro – instrumental, thins back to Rhodes and pad alone, '
                                                   'fades on a sustained warm chord'},
                              'after': {'audio': 'audio/mood-to-music/google-after.m4a',
                                        'duration': 176,
                                        'curve': [0.32,
                                                  0.34,
                                                  0.31,
                                                  0.49,
                                                  0.87,
                                                  0.95,
                                                  0.89,
                                                  0.94,
                                                  0.9,
                                                  0.92,
                                                  0.91,
                                                  0.93,
                                                  1.0,
                                                  0.89,
                                                  0.77,
                                                  0.94,
                                                  0.93,
                                                  0.98,
                                                  0.96,
                                                  0.93,
                                                  0.32,
                                                  0.38,
                                                  0.32,
                                                  0.06],
                                        'arc': True,
                                        'style': 'tired but quietly happy, late-night drive home just before sunrise, '
                                                 'warm downtempo ambient instrumental, no vocals, around 70 BPM, felt '
                                                 'piano and Rhodes as lead, soft analog synth pads, gentle sine bass, '
                                                 'brushed soft percussion, warm tape-hiss texture, major key with '
                                                 'add9/sus chords and one brief lydian lift, hushed dynamics building '
                                                 'to one gentle warm swell then settling and fading, intimate and '
                                                 'cinematic',
                                        'lyrics': '[00:00] intro, solo felt piano, hushed and sparse\n'
                                                  '[00:20] soft synth pad enters, first light on the horizon\n'
                                                  '[00:45] brushed percussion and sine bass join, gentle pulse\n'
                                                  '[01:05] warm swell, fuller pads, quiet contentment\n'
                                                  '[01:30] pulls back to piano and pad alone\n'
                                                  '[01:50] fades out on one sustained chord\n'
                                                  '[Instrumental]'}},
                             {'provider': 'Udio',
                              'model': 'v1.5',
                              'before': {'audio': 'audio/mood-to-music/udio-before.m4a',
                                         'duration': 188,
                                         'curve': [0.64,
                                                   0.71,
                                                   0.63,
                                                   0.63,
                                                   0.89,
                                                   0.99,
                                                   0.42,
                                                   0.59,
                                                   0.9,
                                                   0.93,
                                                   0.94,
                                                   0.95,
                                                   0.82,
                                                   0.52,
                                                   0.38,
                                                   0.87,
                                                   0.95,
                                                   0.94,
                                                   1.0,
                                                   0.72,
                                                   0.26,
                                                   0.6,
                                                   0.4,
                                                   0.2],
                                         'arc': True,
                                         'style': 'slowcore ambient downtempo, 70 BPM, A major with suspended add9 '
                                                  'chords, felt piano lead with simple unhurried 2-3 note phrases, '
                                                  'warm slow-swelling analog synth pad, soft brushed hats and shaker '
                                                  'very low in the mix, sustained upright bass, light tape hiss and '
                                                  'vinyl warmth, intimate late-night production, nostalgic and drowsy '
                                                  'but warm, gentle swell around the midpoint like first light '
                                                  'breaking, no drums kit, no vocals, instrumental, soft fade out '
                                                  'ending',
                                         'lyrics': '[instrumental]'},
                              'after': {'audio': 'audio/mood-to-music/udio-after.m4a',
                                        'duration': 183,
                                        'curve': [0.59,
                                                  0.62,
                                                  0.77,
                                                  0.73,
                                                  0.83,
                                                  0.85,
                                                  0.63,
                                                  0.96,
                                                  0.92,
                                                  0.81,
                                                  0.88,
                                                  0.93,
                                                  0.73,
                                                  0.48,
                                                  0.82,
                                                  0.94,
                                                  0.86,
                                                  0.79,
                                                  0.87,
                                                  0.27,
                                                  0.52,
                                                  1.0,
                                                  0.35,
                                                  0.26],
                                        'arc': False,
                                        'style': 'warm lo-fi downtempo instrumental, 70 BPM, soft Rhodes electric '
                                                 'piano lead, slow analog synth pad, sparse brushed percussion, warm '
                                                 'major key with add9 chords and one brief borrowed minor chord, tape '
                                                 'hiss and soft room reverb, intimate and unhurried, late-night-drive '
                                                 'atmosphere turning to first light, quietly content, gentle dynamic '
                                                 'swell at the midpoint, no vocals',
                                        'lyrics': '[Intro – solo Rhodes, distant, sparse pad underneath]\n'
                                                  '[Build – pad thickens, brushed percussion enters softly]\n'
                                                  '[Peak – second Rhodes line answers the first, warm swell, first '
                                                  'light]\n'
                                                  '[Outro – thins back to pad and Rhodes, sustained chord, fades '
                                                  'out]'}},
                             {'provider': 'Mureka',
                              'model': '9.5',
                              'before': {'audio': 'audio/mood-to-music/mureka-before.m4a',
                                         'duration': 148,
                                         'curve': [0.42,
                                                   0.47,
                                                   0.8,
                                                   0.92,
                                                   0.84,
                                                   0.93,
                                                   0.93,
                                                   0.89,
                                                   0.78,
                                                   0.9,
                                                   0.85,
                                                   0.89,
                                                   0.88,
                                                   0.91,
                                                   1.0,
                                                   0.81,
                                                   0.88,
                                                   0.54,
                                                   0.5,
                                                   0.71,
                                                   0.96,
                                                   0.85,
                                                   0.98,
                                                   0.58],
                                         'arc': True,
                                         'style': 'instrumental, ambient downtempo, slowcore, cinematic chill, 72 BPM, '
                                                  'D major with added 9ths and maj7 colour, felt piano lead, warm '
                                                  'analog synth pad, clean electric guitar with slow chorus and long '
                                                  'reverb, no drum kit, faint tape hiss and vinyl warmth, late-night '
                                                  'drive atmosphere, hazy and tender, drowsy, one gentle swell of '
                                                  'quiet joy before sunrise then receding, intimate, unhurried, no '
                                                  'vocals',
                                         'lyrics': '[Intro - instrumental, sparse felt piano over faint tape hiss and '
                                                   'low engine hum, half-asleep and slow]\n'
                                                   '\n'
                                                   '[Instrumental - warm pad fades in underneath, clean guitar enters '
                                                   'with a soft shimmer, like the first grey light at the horizon]\n'
                                                   '\n'
                                                   '[Instrumental - fullest moment, piano and guitar swell gently '
                                                   'together, a quiet unforced happiness, then begin to ease back]\n'
                                                   '\n'
                                                   '[Instrumental - pull back to piano alone, phrases get sparser and '
                                                   'slower, tape hiss rises slightly]\n'
                                                   '\n'
                                                   '[Outro - instrumental, one held pad note, hiss fades to silence, '
                                                   'engine off]'},
                              'after': {'audio': 'audio/mood-to-music/mureka-after.m4a',
                                        'duration': 150,
                                        'curve': [0.29,
                                                  0.36,
                                                  0.85,
                                                  0.76,
                                                  0.8,
                                                  0.8,
                                                  0.66,
                                                  0.89,
                                                  0.58,
                                                  0.75,
                                                  0.61,
                                                  1.0,
                                                  0.8,
                                                  0.75,
                                                  0.54,
                                                  0.82,
                                                  0.95,
                                                  0.44,
                                                  0.4,
                                                  0.56,
                                                  0.86,
                                                  0.59,
                                                  0.65,
                                                  0.21],
                                        'arc': True,
                                        'style': 'cinematic ambient downtempo, instrumental, tired but quietly happy, '
                                                 'pre-dawn drive home, 70 BPM, rubato loose feel, felt piano and soft '
                                                 'Rhodes-style electric piano lead, slow sustained analog synth pads, '
                                                 'warm major key with added 9ths and one passing minor iv chord, very '
                                                 'soft brushed percussion, distant road hum and tape hiss texture, '
                                                 'intimate close mic, gentle dynamic swells, no vocals',
                                        'lyrics': '[Intro | solo felt piano, distant road hum, very soft]\n'
                                                  '[Build | pads enter underneath, soft brushed pulse fades in, first '
                                                  'light]\n'
                                                  '[Peak | fuller warmth, piano and pads swell gently, maj7 chords]\n'
                                                  '[Outro | thins back to piano alone, pads fade, sustained final '
                                                  'chord, stops after last hit]'}}]}}
