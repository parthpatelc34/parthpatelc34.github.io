/* Akshara transliteration engine: schemes, tokenizer, renderers and typing-guide builder. Shared by /typing/ and /typing/mobile/. */
(function(global){
'use strict';
// ── Scheme Definitions ──
// Each scheme: { name, desc, vowels, consonants, specials }
// Token format: [input, type, deva_codepoint, iast_string, extended?, alt?, name?]
// Types: v=vowel, vi=independent vowel (never a sign), c=consonant, cn=consonant+nukta, s=special,
//        nas=nasalization, sym=symbol, p=punctuation, cap=capitalize, d=digit,
//        x=mark with explicit output per script (alt = {deva?,gujr?,telu?}; missing = the codepoint itself)

const SCHEMES = {};

// ── Marks outside the base Devanagari block: one positional grammar ──
//   {^…} sits on TOP of the akshara, {_…} sits at the BOTTOM, {>…} stands at the SIDE (spacing, after it).
//   The same shape vocabulary works in every position:
//     |  stroke   ||  double   |||  triple   -  bar   .  dot   ..  two dots   ...  three dots
//     o  ring     oo  double ring   c  candra (crescent)   /  \  slants   ^  caret
//   Digits and Akshara syllables on top are the small Sāmaveda numerals and letters.
//   Capital letters name a mark that has no simple shape (K = Kāṭhaka, R = Ṛgvedic …).
//   Type a mark right after the vowel it belongs to: agni{^|}, ka{_-}, sa{>hk}.
const SUP_DIGITS = '⁰¹²³⁴⁵⁶⁷⁸⁹';
const X = (input, cp, iast, name, alt) => [input, 'x', cp, iast, true, alt || null, name];
// same text in Gujarati and Telugu (for marks that only Devanagari encodes)
const both = s => ({gujr: s, telu: s});
// visarga accents are marks drawn onto the visarga, so these codes write the visarga too
const onVisarga = cp => ({deva: '\u0903'+String.fromCodePoint(cp), gujr: '\u0A83'+String.fromCodePoint(cp), telu: '\u0C03'+String.fromCodePoint(cp)});
const VEDIC_TOP = [
  X('{^|}',   0x0951, '\u0301', 'udātta: stroke above'),
  X('{^||}',  0x1CDA, '\u030E', 'double svarita'),
  X('{^|||}', 0x1CDB, '\u030E\u030D', 'triple svarita'),
  X('{^/}',   0x0954, '\u0301', 'acute accent', both('\u0301')),
  X('{^\\}',  0x0953, '\u0300', 'grave accent', both('\u0300')),
  X('{^-}',   0x1CD2, '\u0304', 'prenkha: bar above'),
  X('{^^}',   0x1CD0, '\u0302', 'karshana: caret above'),
  X('{^^|}',  0x1CD1, '\u030C', 'shara: arrow above'),
  X('{^c}',   0x1CF4, '\u0306', 'candra above'),
  X('{^o}',   0x1CF8, '\u030A', 'ring above'),
  X('{^oo}',  0x1CF9, '\u030A\u030A', 'double ring above'),
  X('{^R}',   0x1CE0, '\u0309', 'Ṛgvedic (Kashmiri) svarita: hook above'),
  ...[...'0123456789'].map((d,i) => X(`{^${d}}`, 0xA8E0+i, SUP_DIGITS[i], `Sāmaveda numeral ${d}`, both(SUP_DIGITS[i]))),
  ...[['a','ᵃ'],['u','ᵘ'],['ka','ᵏ'],['na','ⁿ'],['pa','ᵖ'],['ra','ʳ'],['vi','ᵛⁱ']].map(([l,sup],i) =>
    X(`{^${l}}`, 0xA8EA+i, sup, `Sāmaveda letter ${l}`, both(sup))),
  X("{^'}",   0xA8F1, '\u02BC', 'avagraha above', {gujr: '\u0ABD', telu: '\u0C3D'}),
];
const VEDIC_BOTTOM = [
  X('{_-}',   0x0952, '\u0331', 'anudātta: bar below'),
  X('{_.}',   0x1CDD, '\u0323', 'dot below'),
  X('{_..}',  0x1CDE, '\u0324', 'two dots below'),
  X('{_...}', 0x1CDF, '\u0324\u0323', 'three dots below'),
  X('{_|}',   0x1CDC, '\u0329', 'Kāṭhaka anudātta: stroke below'),
  X('{_\\}',  0x1CED, '\u0316', 'tiryak: slant below'),
  X('{_c}',   0x1CD8, '\u032E', 'candra below'),
  X('{_L}',   0x1CD6, '\u0349', 'Yajurvedic independent svarita: angle below'),
  X('{_w}',   0x1CD5, '\u033C', 'Yajurvedic aggravated svarita: double hook below'),
  X('{_K}',   0x1CD7, '\u0328', 'Kāṭhaka independent svarita: hook below'),
  X('{_K2}',  0x1CD9, '\u0328\u0323', 'Kāṭhaka independent svarita (Schroeder)'),
];
const VEDIC_SIDE = [
  // tone signs written beside the akshara
  X('{>-}',   0x1CD4, '\u0335', 'Yajurvedic midline svarita: bar through'),
  X('{>S}',   0x1CE1, '\u0300', 'Atharvavedic independent svarita: tall S'),
  X('{>//}',  0x1CD3, '//', 'nihśvāsa: breath pause'),
  X('{>>}',   0x1CF7, '›', 'atikrama: skip'),
  // visarga with svara: ^ udātta, _ anudātta, - svarita; r = reversed, t = with tail
  X('{>H-}',  0x1CE2, 'ḥ\u0300', 'visarga svarita', onVisarga(0x1CE2)),
  X('{>H^}',  0x1CE3, 'ḥ\u0301', 'visarga udātta', onVisarga(0x1CE3)),
  X('{>H^r}', 0x1CE4, 'ḥ\u0301', 'reversed visarga udātta', onVisarga(0x1CE4)),
  X('{>H^t}', 0x1CE7, 'ḥ\u0301', 'visarga udātta with tail', onVisarga(0x1CE7)),
  X('{>H_}',  0x1CE5, 'ḥ\u0331', 'visarga anudātta', onVisarga(0x1CE5)),
  X('{>H_r}', 0x1CE6, 'ḥ\u0331', 'reversed visarga anudātta', onVisarga(0x1CE6)),
  X('{>H_t}', 0x1CE8, 'ḥ\u0331', 'visarga anudātta with tail', onVisarga(0x1CE8)),
  // half visarga: h alone; hk before k/kh, hp before p/ph
  X('{>h}',   0x1CF2, 'ẖ', 'ardhavisarga'),
  X('{>hr}',  0x1CF3, 'ḫ', 'rotated ardhavisarga'),
  X('{>hk}',  0x1CF5, 'ẖ', 'jihvāmūlīya (before k, kh)'),
  X('{>hp}',  0x1CF6, 'ḫ', 'upadhmānīya (before p, ph)'),
  // anusvāra shapes: i inward, o outward, l left, b both ways; - long
  X('{>Mi}',  0x1CE9, 'ṃ', 'anusvāra antargomukha (facing in)'),
  X('{>Mii}', 0x1CFA, 'ṃṃ', 'double anusvāra antargomukha'),
  X('{>Mo}',  0x1CEA, 'ṃ', 'anusvāra bahirgomukha (facing out)'),
  X('{>Ml}',  0x1CEB, 'ṃ', 'anusvāra vāmagomukha (facing left)'),
  X('{>Mlt}', 0x1CEC, 'ṃ', 'anusvāra vāmagomukha with tail'),
  X('{>Mb}',  0x1CF1, 'ṃ', 'anusvāra ubhayato mukha (both ways)'),
  X('{>M-}',  0x1CEF, 'ṃ\u0304', 'long anusvāra'),
  X('{>M6}',  0x1CEE, 'ṃ\u0304', 'hexiform long anusvāra'),
  X('{>Mr}',  0x1CF0, 'ṃ\u0304', 'rthang long anusvāra'),
  // spacing candrabindu signs (MM is candrabindu in Akshara)
  X('{>MM}',    0xA8F2, 'm\u0310', 'spacing candrabindu', {gujr: '\u0A81', telu: '\u0C01'}),
  X('{>MMv}',   0xA8F3, 'm\u0310', 'candrabindu virāma', {gujr: '\u0A81', telu: '\u0C01'}),
  X('{>MMMMv}', 0xA8F4, 'm\u0310m\u0310', 'double candrabindu virāma', {gujr: '\u0A81', telu: '\u0C01'}),
  X('{>MM2}',   0xA8F5, 'm\u0310²', 'candrabindu two', {gujr: '\u0A81\u0AE8', telu: '\u0C01\u0C68'}),
  X('{>MM3}',   0xA8F6, 'm\u0310³', 'candrabindu three', {gujr: '\u0A81\u0AE9', telu: '\u0C01\u0C69'}),
  X("{>MM'}",   0xA8F7, "m\u0310'", 'candrabindu avagraha', {gujr: '\u0A81\u0ABD', telu: '\u0C01\u0C3D'}),
];
// Manuscript signs: named in words, since they are ornaments and abbreviations rather than marks on a letter
const MANUSCRIPT = [
  X('{siddham}',    0xA8FC, 'siddham', 'siddham: opening sign', {gujr: 'સિદ્ધમ્', telu: '\u0C77'}),
  X('{pushpika}',   0xA8F8, '✿', 'puṣpikā: flower', both('✿')),
  X('{gap}',        0xA8F9, '—', 'gap filler', both('—')),
  X('{caret}',      0xA8FA, '‸', 'caret: insertion', both('‸')),
  X('{headstroke}', 0xA8FB, '‾', 'headstroke', both('‾')),
  X('{head}',       0x11B00, '§', 'head mark', both('§')),
  X('{head-}',      0x11B01, '§', 'head mark with headstroke', both('§')),
  X('{bhale}',      0x11B02, 'bhale', 'bhale', {gujr: 'ભલે', telu: 'భలే'}),
  X('{bhale~}',     0x11B03, 'bhale', 'bhale with hook', {gujr: 'ભલે', telu: 'భలే'}),
  X('{bhale-}',     0x11B04, 'bhale', 'extended bhale', {gujr: 'ભલે', telu: 'భలే'}),
  X('{bhale-~}',    0x11B05, 'bhale', 'extended bhale with hook', {gujr: 'ભલે', telu: 'భలే'}),
  X('{bhale5}',     0x11B06, 'bhale', 'western five-like bhale', {gujr: 'ભલે', telu: 'భలే'}),
  X('{bhale9}',     0x11B07, 'bhale', 'western nine-like bhale', {gujr: 'ભલે', telu: 'భలే'}),
  X('{bhale9r}',    0x11B08, 'bhale', 'reversed nine-like bhale', {gujr: 'ભલે', telu: 'భలే'}),
  X('{mindu}',      0x11B09, '∘', 'mīṇḍu', both('∘')),
];
// Gujarati-only signs (Perso-Arabic marks, rupee); Devanagari and Telugu get the same-shaped Latin combining mark
const GUJARATI_MARKS = [
  X('{Rs}',      0x0AF1, '₹', 'rupee sign', {deva: '₹', telu: '₹'}),
  X('{sukun}',   0x0AFA, '', 'sukun: no vowel', {deva: '\u094D', telu: '\u0C4D'}),
  X('{shadda}',  0x0AFB, '\u0346', 'shadda: doubled', {deva: '\u0346', telu: '\u0346'}),
  X('{maddah}',  0x0AFC, '\u0303', 'maddah: long', {deva: '\u0303', telu: '\u0303'}),
  X('{^n...}',   0x0AFD, '\u20DB', 'three-dot nukta above', {deva: '\u20DB', telu: '\u20DB'}),
  X('{^no}',     0x0AFE, '\u030A', 'circle nukta above', {deva: '\u030A', telu: '\u030A'}),
  X('{^noo}',    0x0AFF, '\u030A\u030A', 'two-circle nukta above', {deva: '\u030A\u030A', telu: '\u030A\u030A'}),
];

// ── Akshara (custom) ──
const AKSHARA_VOWELS = [
  // Core vowels
  ['-R','v',0x0960,'ṝ'],['-L','v',0x0961,'ḹ'],['-r','v',0x090B,'ṛ'],['-l','v',0x090C,'ḷ'],
  ['R','v',0x090B,'ṛ'],
  ['ai','v',0x0910,'ai'],['au','v',0x0914,'au'],
  ['A','v',0x0906,'ā'],['I','v',0x0908,'ī'],['U','v',0x090A,'ū'],
  ['e','v',0x090F,'e'],['o','v',0x0913,'o'],['a','v',0x0905,'a'],['i','v',0x0907,'i'],['u','v',0x0909,'u'],
  // Extended vowels (Marathi, Dravidian, Kashmiri)
  ['(E)','v',0x090D,'æ',true],['(O)','v',0x0911,'ô',true],
  ['(UUE)','v',0x0977,'ŭ̄',true],['(OOE)','v',0x0974,'ȫ',true],
  ['(EE)','v',0x0955,'ǣ',true],['(UE)','v',0x0976,'ŭ',true],
  ['(OE)','v',0x0973,'ö',true],['(AW)','v',0x0975,'aw',true],
  ['(A)','v',0x0972,'æ',true],['(a)','v',0x0904,'ă',true],
  ['(e)','v',0x090E,'ĕ',true],['(o)','v',0x0912,'ŏ',true],
  ['(ay)','v',0xA8FE,'ay',true],
];
// "-" before any vowel forces the independent letter, even after a consonant: ka-i → कइ, -ai → ऐ.
// The vocalic vowels already start with "-", so their forced forms take a second one (--r).
const AKSHARA_INDEPENDENT = [
  ...AKSHARA_VOWELS.map(t => ['-'+t[0], 'vi', t[2], t[3], t[4]]),
  ['-aa','vi',0x0906,'ā'],['-ii','vi',0x0908,'ī'],['-uu','vi',0x090A,'ū'],
];
SCHEMES.akshara = {
  name: 'Akshara',
  desc: 'Custom intuitive scheme. Capitals = retroflex/long. -vowel = independent vowel. (.) for nukta. # capitalizes in IAST. Marks: {^…} top, {_…} bottom, {>…} side.',
  vowels: [
    ['(OM)','sym',0x0950,'oṃ',true],['(JOM)','sym',0xA8FD,'oṃ',true],
    ...AKSHARA_VOWELS, ...AKSHARA_INDEPENDENT,
  ],
  consonants: [
    // Nukta consonants (Perso-Arabic)
    ['kh(.)','cn',0x0916,'x'],['jh(.)','cn',0x091D,'ž'],['Dh(.)','cn',0x0922,'r̤h'],['ph(.)','cn',0x092B,'f'],
    ['k(.)','cn',0x0915,'q'],['g(.)','cn',0x0917,'ġ'],['j(.)','cn',0x091C,'z'],['D(.)','cn',0x0921,'r̤'],
    // Letters that are encoded with their nukta built in
    ['n(.)','c',0x0929,'ṉ'],['r(.)','c',0x0931,'ṟ'],['L(.)','c',0x0934,'ḻ'],
    ['y(.)','cn',0x092F,'ẏ'],['zh(.)','c',0x0979,'ž',true],
    // Core consonants
    ['kh','c',0x0916,'kh'],['gh','c',0x0918,'gh'],['Ch','c',0x091B,'ch'],['ch','c',0x091A,'c'],
    ['jh','c',0x091D,'jh'],['Th','c',0x0920,'ṭh'],['Dh','c',0x0922,'ḍh'],['th','c',0x0925,'th'],
    ['dh','c',0x0927,'dh'],['ph','c',0x092B,'ph'],['bh','c',0x092D,'bh'],['sh','c',0x0936,'ś'],['Sh','c',0x0937,'ṣ'],
    ['G','c',0x0919,'ṅ'],['J','c',0x091E,'ñ'],['T','c',0x091F,'ṭ'],['D','c',0x0921,'ḍ'],['N','c',0x0923,'ṇ'],['L','c',0x0933,'ḻ'],
    ['k','c',0x0915,'k'],['g','c',0x0917,'g'],['j','c',0x091C,'j'],['t','c',0x0924,'t'],['d','c',0x0926,'d'],
    ['n','c',0x0928,'n'],['p','c',0x092A,'p'],['b','c',0x092C,'b'],['m','c',0x092E,'m'],
    ['y','c',0x092F,'y'],['r','c',0x0930,'r'],['l','c',0x0932,'l'],['v','c',0x0935,'v'],
    ['s','c',0x0938,'s'],['h','c',0x0939,'h'],
    // Latin letters with no Akshara meaning of their own: each gives the letter its IAST shows
    ['f','cn',0x092B,'f'],['z','cn',0x091C,'z'],['q','cn',0x0915,'q'],['x','cn',0x0916,'x'],
    ['w','c',0x0935,'v'],['c','c',0x091A,'c'],
    // Sindhi implosives
    ['g(g)','c',0x097B,'g̱',true],['j(j)','c',0x097C,'j̱',true],['D(D)','c',0x097E,'ḍ̱',true],['b(b)','c',0x097F,'ḇ',true],
    // Marwari
    ['D(m)','c',0x0978,'ḍ̤',true],['y(m)','c',0x097A,'ȳ',true],
  ],
  specials: [
    // Core marks
    ['MMMM','s',0x0900,'\u0311',true],['MMM','nas',0x0902,'\u0303'],['MM','s',0x0901,'m\u0310'],['M','s',0x0902,'ṃ'],
    ['H','s',0x0903,'ḥ'],["'",'s',0x093D,"'"],
    // Core punctuation
    ['\\||','p',0,'||'],['\\|','p',0,'|'],['||','p',0x0965,'‖'],['|','p',0x0964,'।'],
    ['<<','p',0,'\u201C'],['>>','p',0,'\u201D'],['<','p',0,'\u2018'],['>','p',0,'\u2019'],
    ['#','cap',0,''],
    // Additional punctuation in the base block
    ['(&)','p',0x0970,'.',true],['(..)','p',0x0971,'·',true],['(?)','p',0x097D,'ʔ',true],
    ...VEDIC_TOP, ...VEDIC_BOTTOM, ...VEDIC_SIDE, ...MANUSCRIPT, ...GUJARATI_MARKS,
  ],
  hasDigits: true,
};

// ── Harvard-Kyoto ──
SCHEMES.hk = {
  name: 'Harvard-Kyoto',
  desc: 'ASCII academic standard. Uppercase = long vowels & retroflex. z = ś, S = ṣ.',
  vowels: [
    ['lRR','v',0x0961,'ḹ'],['lR','v',0x090C,'ḷ'],['RR','v',0x0960,'ṝ'],
    ['ai','v',0x0910,'ai'],['au','v',0x0914,'au'],
    ['A','v',0x0906,'ā'],['I','v',0x0908,'ī'],['U','v',0x090A,'ū'],['R','v',0x090B,'ṛ'],
    ['e','v',0x090F,'e'],['o','v',0x0913,'o'],['a','v',0x0905,'a'],['i','v',0x0907,'i'],['u','v',0x0909,'u'],
  ],
  consonants: [
    ['kh','c',0x0916,'kh'],['gh','c',0x0918,'gh'],['ch','c',0x091B,'ch'],['jh','c',0x091D,'jh'],
    ['Th','c',0x0920,'ṭh'],['Dh','c',0x0922,'ḍh'],['th','c',0x0925,'th'],['dh','c',0x0927,'dh'],
    ['ph','c',0x092B,'ph'],['bh','c',0x092D,'bh'],
    ['G','c',0x0919,'ṅ'],['J','c',0x091E,'ñ'],['T','c',0x091F,'ṭ'],['D','c',0x0921,'ḍ'],['N','c',0x0923,'ṇ'],
    ['k','c',0x0915,'k'],['g','c',0x0917,'g'],['c','c',0x091A,'c'],['j','c',0x091C,'j'],
    ['t','c',0x0924,'t'],['d','c',0x0926,'d'],['n','c',0x0928,'n'],
    ['p','c',0x092A,'p'],['b','c',0x092C,'b'],['m','c',0x092E,'m'],
    ['y','c',0x092F,'y'],['r','c',0x0930,'r'],['l','c',0x0932,'l'],['v','c',0x0935,'v'],
    ['z','c',0x0936,'ś'],['S','c',0x0937,'ṣ'],['s','c',0x0938,'s'],['h','c',0x0939,'h'],
    ['L','c',0x0933,'ḻ'],
  ],
  specials: [
    ['OM','sym',0x0950,'oṃ'],
    ['M','s',0x0902,'ṃ'],['H','s',0x0903,'ḥ'],["'",'s',0x093D,"'"],
    ['\\||','p',0,'||'],['\\|','p',0,'|'],['||','p',0x0965,'‖'],['|','p',0x0964,'।'],
  ],
};

// ── IAST (diacritic input) ──
SCHEMES.iast = {
  name: 'IAST',
  desc: 'International Alphabet of Sanskrit Transliteration. Type diacritics directly (ā ī ū ṛ ṭ ḍ ṇ ś ṣ ṃ ḥ).',
  vowels: [
    ['ai','v',0x0910,'ai'],['au','v',0x0914,'au'],
    ['ā','v',0x0906,'ā'],['ī','v',0x0908,'ī'],['ū','v',0x090A,'ū'],
    ['ṝ','v',0x0960,'ṝ'],['ṛ','v',0x090B,'ṛ'],['ḹ','v',0x0961,'ḹ'],['ḷ','v',0x090C,'ḷ'],
    ['e','v',0x090F,'e'],['o','v',0x0913,'o'],['a','v',0x0905,'a'],['i','v',0x0907,'i'],['u','v',0x0909,'u'],
  ],
  consonants: [
    ['kh','c',0x0916,'kh'],['gh','c',0x0918,'gh'],['ch','c',0x091B,'ch'],['jh','c',0x091D,'jh'],
    ['ṭh','c',0x0920,'ṭh'],['ḍh','c',0x0922,'ḍh'],['th','c',0x0925,'th'],['dh','c',0x0927,'dh'],
    ['ph','c',0x092B,'ph'],['bh','c',0x092D,'bh'],
    ['ṅ','c',0x0919,'ṅ'],['ñ','c',0x091E,'ñ'],['ṭ','c',0x091F,'ṭ'],['ḍ','c',0x0921,'ḍ'],['ṇ','c',0x0923,'ṇ'],
    ['k','c',0x0915,'k'],['g','c',0x0917,'g'],['c','c',0x091A,'c'],['j','c',0x091C,'j'],
    ['t','c',0x0924,'t'],['d','c',0x0926,'d'],['n','c',0x0928,'n'],
    ['p','c',0x092A,'p'],['b','c',0x092C,'b'],['m','c',0x092E,'m'],
    ['y','c',0x092F,'y'],['r','c',0x0930,'r'],['l','c',0x0932,'l'],['v','c',0x0935,'v'],
    ['ś','c',0x0936,'ś'],['ṣ','c',0x0937,'ṣ'],['s','c',0x0938,'s'],['h','c',0x0939,'h'],
    ['ḻ','c',0x0933,'ḻ'],
  ],
  specials: [
    ['oṃ','sym',0x0950,'oṃ'],
    ['ṃ','s',0x0902,'ṃ'],['ḥ','s',0x0903,'ḥ'],["'",'s',0x093D,"'"],
    ['\\||','p',0,'||'],['\\|','p',0,'|'],['||','p',0x0965,'‖'],['|','p',0x0964,'।'],
  ],
};

// ── ITRANS ──
SCHEMES.itrans = {
  name: 'ITRANS',
  desc: 'Popular internet standard. ch/Ch for च/छ, sh/Sh for श/ष, ~N/~n for ṅ/ñ.',
  vowels: [
    ['RRI','v',0x0960,'ṝ'],['RRi','v',0x090B,'ṛ'],['LLi','v',0x090C,'ḷ'],['LLI','v',0x0961,'ḹ'],
    ['R^I','v',0x0960,'ṝ'],['R^i','v',0x090B,'ṛ'],['L^i','v',0x090C,'ḷ'],['L^I','v',0x0961,'ḹ'],
    ['ai','v',0x0910,'ai'],['au','v',0x0914,'au'],
    ['aa','v',0x0906,'ā'],['ii','v',0x0908,'ī'],['uu','v',0x090A,'ū'],
    ['A','v',0x0906,'ā'],['I','v',0x0908,'ī'],['U','v',0x090A,'ū'],
    ['e','v',0x090F,'e'],['o','v',0x0913,'o'],['a','v',0x0905,'a'],['i','v',0x0907,'i'],['u','v',0x0909,'u'],
  ],
  consonants: [
    ['chh','c',0x091B,'ch'],['Ch','c',0x091B,'ch'],['shh','c',0x0937,'ṣ'],['Sh','c',0x0937,'ṣ'],
    ['~N','c',0x0919,'ṅ'],['N^','c',0x0919,'ṅ'],['~n','c',0x091E,'ñ'],['JN','c',0x091E,'ñ'],['GY','c',0x091E,'ñ'],
    ['kh','c',0x0916,'kh'],['gh','c',0x0918,'gh'],['ch','c',0x091A,'c'],['jh','c',0x091D,'jh'],
    ['Th','c',0x0920,'ṭh'],['Dh','c',0x0922,'ḍh'],['th','c',0x0925,'th'],['dh','c',0x0927,'dh'],
    ['ph','c',0x092B,'ph'],['bh','c',0x092D,'bh'],['sh','c',0x0936,'ś'],
    ['T','c',0x091F,'ṭ'],['D','c',0x0921,'ḍ'],['N','c',0x0923,'ṇ'],['L','c',0x0933,'ḻ'],
    ['k','c',0x0915,'k'],['g','c',0x0917,'g'],['j','c',0x091C,'j'],
    ['t','c',0x0924,'t'],['d','c',0x0926,'d'],['n','c',0x0928,'n'],
    ['p','c',0x092A,'p'],['b','c',0x092C,'b'],['m','c',0x092E,'m'],
    ['y','c',0x092F,'y'],['r','c',0x0930,'r'],['l','c',0x0932,'l'],['v','c',0x0935,'v'],['w','c',0x0935,'v'],
    ['s','c',0x0938,'s'],['h','c',0x0939,'h'],
  ],
  specials: [
    ['AUM','sym',0x0950,'oṃ'],['OM','sym',0x0950,'oṃ'],
    ['.N','s',0x0901,'m\u0310'],['.m','s',0x0902,'ṃ'],['M','s',0x0902,'ṃ'],['H','s',0x0903,'ḥ'],
    ['.a','s',0x093D,"'"],['\\||','p',0,'||'],['\\|','p',0,'|'],['||','p',0x0965,'‖'],['|','p',0x0964,'।'],
  ],
};

// ── SLP1 ──
SCHEMES.slp1 = {
  name: 'SLP1',
  desc: 'Sanskrit Library Phonetic. Every phoneme = one ASCII character. Case-sensitive.',
  vowels: [
    ['A','v',0x0906,'ā'],['I','v',0x0908,'ī'],['U','v',0x090A,'ū'],
    ['F','v',0x0960,'ṝ'],['f','v',0x090B,'ṛ'],['X','v',0x0961,'ḹ'],['x','v',0x090C,'ḷ'],
    ['E','v',0x0910,'ai'],['O','v',0x0914,'au'],
    ['e','v',0x090F,'e'],['o','v',0x0913,'o'],['a','v',0x0905,'a'],['i','v',0x0907,'i'],['u','v',0x0909,'u'],
  ],
  consonants: [
    ['K','c',0x0916,'kh'],['G','c',0x0918,'gh'],['C','c',0x091B,'ch'],['J','c',0x091D,'jh'],
    ['W','c',0x0920,'ṭh'],['Q','c',0x0922,'ḍh'],['T','c',0x0925,'th'],['D','c',0x0927,'dh'],
    ['P','c',0x092B,'ph'],['B','c',0x092D,'bh'],
    ['N','c',0x0919,'ṅ'],['Y','c',0x091E,'ñ'],['R','c',0x0923,'ṇ'],['L','c',0x0933,'ḻ'],
    ['w','c',0x091F,'ṭ'],['q','c',0x0921,'ḍ'],
    ['S','c',0x0936,'ś'],['z','c',0x0937,'ṣ'],
    ['k','c',0x0915,'k'],['g','c',0x0917,'g'],['c','c',0x091A,'c'],['j','c',0x091C,'j'],
    ['t','c',0x0924,'t'],['d','c',0x0926,'d'],['n','c',0x0928,'n'],
    ['p','c',0x092A,'p'],['b','c',0x092C,'b'],['m','c',0x092E,'m'],
    ['y','c',0x092F,'y'],['r','c',0x0930,'r'],['l','c',0x0932,'l'],['v','c',0x0935,'v'],
    ['s','c',0x0938,'s'],['h','c',0x0939,'h'],
  ],
  specials: [
    ['oM','sym',0x0950,'oṃ'],
    ['M','s',0x0902,'ṃ'],['H','s',0x0903,'ḥ'],["'",'s',0x093D,"'"],
    ['\\||','p',0,'||'],['\\|','p',0,'|'],['||','p',0x0965,'‖'],['|','p',0x0964,'।'],
  ],
};

// ── Velthuis ──
SCHEMES.velthuis = {
  name: 'Velthuis',
  desc: 'TeX-oriented scheme. Long vowels doubled (aa, ii). Dots for retroflex (.t .d .n). "s for ś, .s for ṣ.',
  vowels: [
    ['.rr','v',0x0960,'ṝ'],['.r','v',0x090B,'ṛ'],['.ll','v',0x0961,'ḹ'],['.l','v',0x090C,'ḷ'],
    ['ai','v',0x0910,'ai'],['au','v',0x0914,'au'],
    ['aa','v',0x0906,'ā'],['ii','v',0x0908,'ī'],['uu','v',0x090A,'ū'],
    ['e','v',0x090F,'e'],['o','v',0x0913,'o'],['a','v',0x0905,'a'],['i','v',0x0907,'i'],['u','v',0x0909,'u'],
  ],
  consonants: [
    ['.th','c',0x0920,'ṭh'],['.dh','c',0x0922,'ḍh'],['"s','c',0x0936,'ś'],['.s','c',0x0937,'ṣ'],
    ['.t','c',0x091F,'ṭ'],['.d','c',0x0921,'ḍ'],['.n','c',0x0923,'ṇ'],
    ['"n','c',0x0919,'ṅ'],['~n','c',0x091E,'ñ'],
    ['kh','c',0x0916,'kh'],['gh','c',0x0918,'gh'],['ch','c',0x091B,'ch'],['jh','c',0x091D,'jh'],
    ['th','c',0x0925,'th'],['dh','c',0x0927,'dh'],['ph','c',0x092B,'ph'],['bh','c',0x092D,'bh'],
    ['k','c',0x0915,'k'],['g','c',0x0917,'g'],['c','c',0x091A,'c'],['j','c',0x091C,'j'],
    ['t','c',0x0924,'t'],['d','c',0x0926,'d'],['n','c',0x0928,'n'],
    ['p','c',0x092A,'p'],['b','c',0x092C,'b'],['m','c',0x092E,'m'],
    ['y','c',0x092F,'y'],['r','c',0x0930,'r'],['l','c',0x0932,'l'],['v','c',0x0935,'v'],
    ['s','c',0x0938,'s'],['h','c',0x0939,'h'],
    ['L','c',0x0933,'ḻ'],
  ],
  specials: [
    ['OM','sym',0x0950,'oṃ'],
    ['.m','s',0x0902,'ṃ'],['M','s',0x0902,'ṃ'],['.h','s',0x0903,'ḥ'],
    ['.a','s',0x093D,"'"],
    ['\\||','p',0,'||'],['\\|','p',0,'|'],['||','p',0x0965,'‖'],['|','p',0x0964,'।'],
  ],
};


// ── Engine ──
const DEP_VOWEL_SIGN = {
  0x0905:null,0x0906:0x093E,0x0907:0x093F,0x0908:0x0940,0x0909:0x0941,0x090A:0x0942,
  0x090B:0x0943,0x0960:0x0944,0x090C:0x0962,0x0961:0x0963,0x090D:0x0945,
  0x090E:0x0946,0x090F:0x0947,0x0910:0x0948,0x0911:0x0949,0x0912:0x094A,0x0913:0x094B,0x0914:0x094C,
  0x0904:null,0x0972:0x0945,0x0973:0x093A,0x0974:0x093B,0x0975:0x094F,
  0x0976:0x0956,0x0977:0x0957,0x0955:0x0955,0xA8FE:0xA8FF,
};
const VIRAMA=0x094D, NUKTA=0x093C, DEVA_DIGIT=0x0966, ANUDATTA=0x0952;

// ── Filling the gaps between scripts ──
// Gujarati and Telugu mirror the Devanagari block at a fixed offset, but only where the same letter exists.
// EQUIV lists the Devanagari codepoints whose offset partner is that same letter (checked against UnicodeData);
// GAP gives the nearest in-script text for everything else, so no output box ever shows another script.
const OFFSET={deva:0,gujr:0x0180,telu:0x0300};
const EQUIV={
  gujr:[[0x0901,0x0903],[0x0905,0x090D],[0x090F,0x0911],[0x0913,0x0928],[0x092A,0x0930],[0x0932,0x0933],[0x0935,0x0939],
        [0x093C,0x0945],[0x0947,0x0949],[0x094B,0x094D],[0x0950,0x0950],[0x0960,0x0963],[0x0966,0x0970],[0x0979,0x0979]],
  telu:[[0x0901,0x0903],[0x0905,0x090C],[0x090E,0x0910],[0x0912,0x0928],[0x092A,0x0939],[0x093C,0x0944],[0x0946,0x0948],
        [0x094A,0x094D],[0x0960,0x0963],[0x0966,0x096F]],
};
const inEquiv=(script,cp)=>EQUIV[script].some(([lo,hi])=>cp>=lo&&cp<=hi);
const GAP={
  gujr:{
    0x0900:'\u0A81',                                   // inverted candrabindu → candrabindu
    0x0904:'\u0A85',0x090E:'\u0A8F',0x0912:'\u0A93',   // short a/e/o → a/e/o
    0x0946:'\u0AC7',0x094A:'\u0ACB',
    0x0929:'\u0AA8\u0ABC',0x0931:'\u0AB0\u0ABC',0x0934:'\u0AB3\u0ABC', // ऩ ऱ ऴ → letter + nukta
    0x0972:'\u0A8D',                                   // candra a → candra e (ઍ)
    0x0973:'\u0A93',0x0974:'\u0A93',0x0975:'\u0A94',0x0976:'\u0A89',0x0977:'\u0A8A', // Kashmiri vowels
    0x093A:'\u0ACB',0x093B:'\u0ACB',0x094F:'\u0ACC',0x0955:'\u0AC5',0x0956:'\u0AC1',0x0957:'\u0AC2',
    0x0978:'\u0AA1',0x097A:'\u0AAF',                   // Marwari dda, heavy ya
    0x097B:'\u0A97\u0952',0x097C:'\u0A9C\u0952',0x097E:'\u0AA1\u0952',0x097F:'\u0AAC\u0952', // implosives, pasted
    0x0971:'\u00B7',0x097D:'\u02BC',
    0x0953:'\u0300',0x0954:'\u0301',0x094E:'\u0AC7',
    0xA8FD:'\u0AD0',0xA8FE:'\u0A90',0xA8FF:'\u0AC8',   // Jain om, ay
  },
  telu:{
    0x0900:'\u0C00',                                   // inverted candrabindu → candrabindu above
    0x0904:'\u0C05',0x090D:'\u0C0E',0x0911:'\u0C12',0x0945:'\u0C46',0x0949:'\u0C4A',
    0x0929:'\u0C28\u0C3C',
    0x0950:'\u0C13\u0C02',                             // ఓం
    0x0972:'\u0C0E',
    0x0973:'\u0C13',0x0974:'\u0C13',0x0975:'\u0C14',0x0976:'\u0C09',0x0977:'\u0C0A',
    0x093A:'\u0C4B',0x093B:'\u0C4B',0x094F:'\u0C4C',0x0955:'\u0C47',0x0956:'\u0C41',0x0957:'\u0C42',
    0x0978:'\u0C21',0x0979:'\u0C1D\u0C3C',0x097A:'\u0C2F',
    0x097B:'\u0C17\u0952',0x097C:'\u0C1C\u0952',0x097E:'\u0C21\u0952',0x097F:'\u0C2C\u0952',
    0x0970:'.',0x0971:'\u00B7',0x097D:'\u02BC',
    0x0953:'\u0300',0x0954:'\u0301',0x094E:'\u0C47',
    0xA8FD:'\u0C13\u0C02',0xA8FE:'\u0C10',0xA8FF:'\u0C48',
  },
};
// Independent vowels with no letter of their own
const INDEP={0x0955:{deva:'\u0905\u0955',gujr:'\u0A8D',telu:'\u0C0F'}};
// Sindhi implosives outside Devanagari: the letter with a bar below, the older Sindhi convention
const IMPLOSIVE={0x097B:0x0917,0x097C:0x091C,0x097E:0x0921,0x097F:0x092C};
// Codepoints every Indic script shares (Unicode lists them for Gujarati and Telugu too)
const SHARED=new Set([0x0951,0x0952,0x0964,0x0965]);
function glyph(cp,script){
  if(script==='deva') return String.fromCodePoint(cp);
  const g=GAP[script][cp];
  if(g!==undefined) return g;
  if(inEquiv(script,cp)) return String.fromCodePoint(cp+OFFSET[script]);
  return String.fromCodePoint(cp); // shared or script-neutral (Vedic Extensions)
}

let ALL_TOKENS = buildTokens('akshara');
function buildTokens(schemeId) {
  const s = SCHEMES[schemeId];
  const all = [...s.vowels, ...s.consonants, ...s.specials];
  all.sort((a,b) => b[0].length - a[0].length);
  return all;
}
const IAST_TOKENS = buildTokens('iast');

// Indic letters typed or pasted directly: Devanagari, Gujarati or Telugu, read back to their Devanagari codepoint
const INDIC_IN={gujr:[0x0A80,0x0AFF],telu:[0x0C00,0x0C7F]};
function indicSource(cp){
  if(cp>=0x0900&&cp<=0x097F) return cp;
  for(const sc in INDIC_IN){
    const [lo,hi]=INDIC_IN[sc];
    if(cp>=lo&&cp<=hi){
      const d=cp-OFFSET[sc];
      if(inEquiv(sc,d)&&!GAP[sc][d]) return d;
      if(sc==='telu'&&cp===0x0C31) return 0x0931;
      if(sc==='telu'&&cp===0x0C34) return 0x0934;
    }
  }
  return null;
}
// Letters only Gujarati or Telugu has, read as the nearest Devanagari (kept as they are in their own script)
const RAW_MAP={
  0x0C00:[0x0901],0x0C04:[0x0902],0x0C55:[],0x0C56:[],0x0C7F:[],
  0x0C58:[0x091A],0x0C59:[0x091C,NUKTA],0x0C5A:[0x0931],0x0C5C:[0x0936,VIRAMA,0x0930,0x0940],0x0C5D:[0x0928,VIRAMA],
  0x0C78:[0x0966],0x0C79:[0x0967],0x0C7A:[0x0968],0x0C7B:[0x0969],0x0C7C:[0x0967],0x0C7D:[0x0968],0x0C7E:[0x0969],
};
const scriptOf=cp=>cp>=0x0A80&&cp<=0x0AFF?'gujr':cp>=0x0C00&&cp<=0x0C7F?'telu':'deva';
function rawTokens(ch,cp){
  // Gujarati-only marks and the Telugu siddham are the same signs the {…} codes type
  const mark=cp===0x0C77?MANUSCRIPT.find(t=>t[0]==='{siddham}'):GUJARATI_MARKS.find(t=>t[2]===cp);
  if(mark) return [mark];
  const origin=scriptOf(cp);
  const cps=RAW_MAP[cp]||(indicSource(cp)!==null?[indicSource(cp)]:null);
  if(!cps) return null;
  // [text,'r',devaCp,'',originScript,originText|null]: the origin script gets the original text once
  if(!cps.length) return [[ch,'r',null,'',origin,ch]];
  return cps.map((d,k)=>[ch,'r',d,'',origin,k?'':ch]);
}
function matchAt(list,src,i){
  for(const tok of list) if(src.startsWith(tok[0],i)) return tok;
  return null;
}
function tokenize(src) {
  const scheme = SCHEMES[activeSchemeId];
  // precomposed Indic letters (क़, ऩ …) split into letter + nukta; Latin input is left untouched
  src = src.replace(/[\u0900-\u097F]/g, ch => ch.normalize('NFD'));
  const tokens = [];
  let i = 0;
  while (i < src.length) {
    const ch=src[i];
    if (scheme.hasDigits && ch>='0' && ch<='9') {
      tokens.push([ch,'d',parseInt(ch),ch]);
      i++; continue;
    }
    let tok = matchAt(ALL_TOKENS,src,i);
    // a capital the scheme does not use reads as its small letter and stays capital in IAST (Bhaj → भज्, Bhaj)
    if (!tok && ch>='A' && ch<='Z') {
      tok = matchAt(ALL_TOKENS, src.slice(0,i)+ch.toLowerCase()+src.slice(i+1), i);
      if (tok) tokens.push(['','cap',0,'']);
    }
    // IAST diacritics are understood in every scheme (ā, ṣ, ṃ …)
    if (!tok && ch.charCodeAt(0)>0x7F && activeSchemeId!=='iast') tok = matchAt(IAST_TOKENS,src,i);
    if (tok) { tokens.push(tok); i+=tok[0].length; continue; }
    const cp=src.codePointAt(i), len=cp>0xFFFF?2:1;
    const raw=rawTokens(src.substr(i,len),cp);
    if (raw) tokens.push(...raw);
    else tokens.push([src.substr(i,len),'o',cp,src.substr(i,len)]);
    i+=len;
  }
  return tokens;
}

function renderIndic(tokens, script) {
  let out='';
  for (let i=0;i<tokens.length;i++) {
    const t=tokens[i], type=t[1], cp=t[2];
    if (type==='c'||type==='cn') {
      let post='';
      if (script!=='deva'&&IMPLOSIVE[cp]) { out+=glyph(IMPLOSIVE[cp],script); post=String.fromCodePoint(ANUDATTA); }
      else out+=glyph(cp,script);
      if (type==='cn') out+=glyph(NUKTA,script);
      let j=i+1; while (tokens[j]&&tokens[j][1]==='cap') j++; // capitals do not split a syllable
      const next=tokens[j];
      if (next&&next[1]==='v') {
        const sign=DEP_VOWEL_SIGN[next[2]];
        if (sign!==null&&sign!==undefined) out+=glyph(sign,script);
        i=j;
      } else out+=glyph(VIRAMA,script);
      out+=post;
    }
    else if (type==='v'||type==='vi') out+=(INDEP[cp]&&INDEP[cp][script])||glyph(cp,script);
    else if (type==='r') out+=(t[4]===script&&t[4]!=='deva')?t[5]:(cp===null?'':glyph(cp,script));
    else if (type==='s'||type==='nas'||type==='sym') out+=glyph(cp,script);
    else if (type==='x') out+=(t[5]&&t[5][script]!==undefined)?t[5][script]:String.fromCodePoint(cp);
    else if (type==='d') out+=glyph(DEVA_DIGIT+cp,script);
    else if (type==='p') out+=cp>0?glyph(cp,script):t[3];
    else if (type==='cap') {}
    else out+=t[0];
  }
  return out;
}

// Reading Indic text back into IAST: tables built from the Akshara scheme itself
const REV_IAST=new Map(), REV_SIGN=new Map();
for (const t of [...SCHEMES.akshara.vowels,...SCHEMES.akshara.consonants,...SCHEMES.akshara.specials]) {
  if (!['v','c','s','sym','p'].includes(t[1])||!t[2]||REV_IAST.has(t[2])) continue;
  REV_IAST.set(t[2],t[3]);
}
for (const [v,s] of Object.entries(DEP_VOWEL_SIGN)) if (s&&!REV_SIGN.has(s)) REV_SIGN.set(s,REV_IAST.get(+v));
const NUKTA_IAST={0x0915:'q',0x0916:'x',0x0917:'ġ',0x091C:'z',0x091D:'ž',0x0921:'r̤',0x0922:'r̤h',0x092B:'f',0x092F:'ẏ',0x0928:'ṉ',0x0930:'ṟ',0x0933:'ḻ'};
const isConsonant=cp=>(cp>=0x0915&&cp<=0x0939)||(cp>=0x0978&&cp<=0x097F&&cp!==0x097D);
function rawIAST(tokens,i){
  // returns [text, tokens consumed]
  const cp=tokens[i][2];
  if (cp===null) return ['',1];
  const at=k=>tokens[i+k]&&tokens[i+k][1]==='r'?tokens[i+k][2]:null;
  if (isConsonant(cp)) {
    let s=REV_IAST.get(cp)||'', n=1;
    if (at(n)===NUKTA) { s=NUKTA_IAST[cp]||s; n++; }
    const nx=at(n);
    if (nx===VIRAMA) return [s,n+1];
    if (nx!==null&&REV_SIGN.has(nx)) return [s+REV_SIGN.get(nx),n+1];
    return [s+'a',n];
  }
  if (cp>=DEVA_DIGIT&&cp<=DEVA_DIGIT+9) return [String(cp-DEVA_DIGIT),1];
  if (cp===VIRAMA||cp===NUKTA) return ['',1];
  if (REV_SIGN.has(cp)) return [REV_SIGN.get(cp),1];
  if (cp===0x0951) return ['\u0301',1];
  if (cp===0x0952) return ['\u0331',1];
  if (cp===0x0953) return ['\u0300',1];
  if (cp===0x0954) return ['\u0301',1];
  if (cp===0x094E) return ['',1];
  return [REV_IAST.has(cp)?REV_IAST.get(cp):String.fromCodePoint(cp),1];
}

function renderIAST(tokens) {
  let out='',cap=false;
  for (let i=0;i<tokens.length;i++) {
    const [,type,,iast]=tokens[i];
    if (type==='cap'){cap=true;continue;}
    if (type==='nas'){out+='\u0303';continue;}
    if (type==='d'){out+=iast;continue;}
    let s=iast;
    if (type==='r'){const [txt,n]=rawIAST(tokens,i);s=txt;i+=n-1;}
    // a separately written i or u after a reads with a diaeresis, so it is not taken for ai/au
    if (type==='vi'&&/^[iuīū]/.test(s)&&/a$/.test(out)) s=s.normalize('NFD').replace(/^([iu])/,'$1\u0308').normalize('NFC');
    if (cap&&s.length>0){s=s[0].toUpperCase()+s.slice(1);cap=false;}
    out+=s;
  }
  return out;
}

function makeTable(rows) {
  const named=rows.some(r=>typeof r!=='string'&&r[6]);
  const cols=named?4:3;
  let h=`<table class="scheme-table"><tr><th>Input</th><th>IAST</th><th>Devanāgarī</th>${named?'<th>Mark</th>':''}</tr>`;
  const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  for (const r of rows) {
    if (typeof r === 'string') { h+=`<tr><td colspan="${cols}" class="scheme-section">${esc(r)}</td></tr>`; continue; }
    if (r.note) { h+=`<tr><td colspan="${cols}" class="scheme-note">${esc(r.note)}</td></tr>`; continue; }
    let iast=r[3]||'', deva='';
    if(r[1]==='nas') iast='◌̃ (tilde)';
    try {
      if(r[1]==='x') deva=r[5]&&r[5].deva!==undefined?r[5].deva:String.fromCodePoint(r[2]);
      else if(r[1]==='vi'||r[1]==='v') deva=(INDEP[r[2]]&&INDEP[r[2]].deva)||String.fromCodePoint(r[2]);
      else if(r[1]==='cn') deva=String.fromCodePoint(r[2],NUKTA);
      else if(r[1]==='p'&&!r[2]) deva=r[3];
      else if(r[1]==='cap') { iast='#→Capitalize'; deva='—'; }
      else deva=String.fromCodePoint(r[2]);
    } catch(e) { deva='?'; }
    if(/^\p{M}/u.test(deva)) deva='◌'+deva;
    if(/^\p{M}/u.test(iast)) iast='◌'+iast;
    h+=`<tr><td>${esc(r[0])}</td><td>${esc(iast)}</td><td>${esc(deva)}</td>${named?`<td>${esc(r[6]||'')}</td>`:''}</tr>`;
  }
  h+='</table>';
  return h;
}

function dedup(arr) {
  const seen=new Set(); return arr.filter(t=>{if(typeof t==='string'||t.note)return true;const k=t[2]+'-'+t[1]+'-'+(t[1]==='x'?t[0]:'');if(seen.has(k))return false;seen.add(k);return true;});
}
const note=text=>({note:text});
// Typing guide for a scheme: { title, desc, tabs:[{id,label,html}] }. One tab for flat schemes.
function buildGuide(schemeId) {
  const s=SCHEMES[schemeId];
  const out={title:s.name+' Typing Guide',desc:s.desc,tabs:[]};

  if (schemeId==='akshara') {
    const coreV=s.vowels.filter(t=>t[1]==='v'&&!t[4]);
    const coreC=s.consonants.filter(t=>!t[4]&&t[1]==='c');
    const byCp=cps=>coreC.filter(t=>cps.includes(t[2])&&t[0].length<=2&&!['w','c'].includes(t[0]));
    const coreNukta=s.consonants.filter(t=>t[0].includes('(.)'));
    const coreS=s.specials.filter(t=>!t[4]&&t[1]!=='x');

    const coreRows=dedup(['Vowels',...coreV,
      'Independent vowels',note('Put - before a vowel to write it as its own letter, even after a consonant: ka-i → कइ, pra-uga → प्रउग.'),
      ...s.vowels.filter(t=>t[1]==='vi'&&!t[4]&&!t[0].startsWith('--')),
      'Gutturals',...byCp([0x0915,0x0916,0x0917,0x0918,0x0919]),
      'Palatals',...byCp([0x091A,0x091B,0x091C,0x091D,0x091E]),
      'Retroflexes',...byCp([0x091F,0x0920,0x0921,0x0922,0x0923]),
      'Dentals',...byCp([0x0924,0x0925,0x0926,0x0927,0x0928]),
      'Labials',...byCp([0x092A,0x092B,0x092C,0x092D,0x092E]),
      'Semivowels & Sibilants',...byCp([0x092F,0x0930,0x0932,0x0933,0x0935,0x0936,0x0937,0x0938,0x0939]),
      'Nukta (Perso-Arabic)',...coreNukta,
      'Spare Latin letters',note('f z q x give the nukta letters their IAST shows; w = v, c = ch.'),
      ...s.consonants.filter(t=>['f','z','q','x','w','c'].includes(t[0])),
      'Marks & Punctuation',...coreS,
      'Anything else',note('Capitals with no meaning of their own read as small letters (B → b). IAST letters (ā ṣ ṃ) work as typed. Devanāgarī, Gujarātī or Telugu text pasted in is converted to the other three.')]);

    const extRows=dedup(['Extended vowels (Marathi, Dravidian, Kashmiri)',...s.vowels.filter(t=>t[1]==='v'&&t[4]),
      'Om',...s.vowels.filter(t=>t[1]==='sym'),
      'Sindhi implosives',...s.consonants.filter(t=>[0x097B,0x097C,0x097E,0x097F].includes(t[2])),
      'Marwari & Avestan',...s.consonants.filter(t=>[0x0978,0x097A,0x0979].includes(t[2])),
      'Base-block extras',...s.specials.filter(t=>t[4]&&t[1]!=='x'),
      'Gujarātī-only signs',note('Devanāgarī and Telugu get the same-shaped mark.'),...GUJARATI_MARKS]);

    const shapes='Shapes: | stroke · - bar · . dot · o ring · c candra · / \\ slants · ^ caret. Type a mark right after its vowel: agni{^|}, ka{_-}.';
    const topRows=dedup([note('{^…} sits on top of the akshara. '+shapes),
      'Accents',...VEDIC_TOP.filter(t=>!/^\{\^([0-9']|[a-z]+)\}$/.test(t[0])),
      'Inverted candrabindu',...s.specials.filter(t=>t[0]==='MMMM'),
      'Sāmaveda numerals',...VEDIC_TOP.filter(t=>/^\{\^[0-9]\}$/.test(t[0])),
      'Sāmaveda letters',...VEDIC_TOP.filter(t=>/^\{\^([a-z]+|')\}$/.test(t[0]))]);
    const bottomRows=dedup([note('{_…} sits at the bottom of the akshara. '+shapes),
      'Accents',...VEDIC_BOTTOM]);
    const sideRows=dedup([note('{>…} stands at the side, after the akshara. H = visarga, h = half visarga, M = anusvāra, MM = candrabindu.'),
      'Tone signs',...VEDIC_SIDE.filter(t=>!/^\{>(H|h|M)/.test(t[0])),
      'Visarga with svara (^ udātta, _ anudātta, - svarita; r reversed, t tail)',...VEDIC_SIDE.filter(t=>t[0].startsWith('{>H')),
      'Half visarga (hk before k/kh, hp before p/ph)',...VEDIC_SIDE.filter(t=>t[0].startsWith('{>h')),
      'Anusvāra (i in, o out, l left, b both; - long)',...VEDIC_SIDE.filter(t=>/^\{>M[^M]/.test(t[0])),
      'Candrabindu',...VEDIC_SIDE.filter(t=>t[0].startsWith('{>MM'))]);
    const msRows=dedup([note('Manuscript signs are spelled out in braces.'),...MANUSCRIPT]);

    out.tabs=[
      {id:'core',label:'Core',html:makeTable(coreRows)},
      {id:'ext',label:'Extended',html:makeTable(extRows)},
      {id:'top',label:'Top {^}',html:makeTable(topRows)},
      {id:'bottom',label:'Bottom {_}',html:makeTable(bottomRows)},
      {id:'side',label:'Side {>}',html:makeTable(sideRows)},
      {id:'ms',label:'Manuscript',html:makeTable(msRows)},
    ];
  } else {
    const seen=new Set();
    const vowels=s.vowels.filter(t=>{if(seen.has(t[2]))return false;seen.add(t[2]);return true;});
    const cSeen=new Set();
    const cons=s.consonants.filter(t=>{const k=t[2]+(t[1]==='cn'?9999:0);if(cSeen.has(k))return false;cSeen.add(k);return true;});
    const classMap=[['Gutturals',[0x0915,0x0916,0x0917,0x0918,0x0919]],['Palatals',[0x091A,0x091B,0x091C,0x091D,0x091E]],
      ['Retroflexes',[0x091F,0x0920,0x0921,0x0922,0x0923]],['Dentals',[0x0924,0x0925,0x0926,0x0927,0x0928]],
      ['Labials',[0x092A,0x092B,0x092C,0x092D,0x092E]],['Semivowels & Sibilants',[0x092F,0x0930,0x0932,0x0933,0x0935,0x0936,0x0937,0x0938,0x0939]]];
    const rows=['Vowels',...vowels];
    for(const [title,cps] of classMap){const r=cons.filter(t=>cps.includes(t[2]));if(r.length)rows.push(title,...r);}
    const nukta=cons.filter(t=>t[1]==='cn');if(nukta.length)rows.push('Nukta',...nukta);
    const specRows=s.specials.filter(t=>t[1]==='s'||t[1]==='nas'||t[1]==='sym');
    const sDedup=[];const sSeen=new Set();for(const t of specRows){if(!sSeen.has(t[0])){sSeen.add(t[0]);sDedup.push(t);}}
    if(sDedup.length)rows.push('Marks',...sDedup);
    const punct=s.specials.filter(t=>t[1]==='p');if(punct.length)rows.push('Punctuation',...punct);
    rows.push('Anything else',note('IAST letters (ā ṣ ṃ) work as typed. Devanāgarī, Gujarātī or Telugu text pasted in is converted to the other three.'));
    out.tabs=[{id:'all',label:'All',html:makeTable(dedup(rows))}];
  }
  return out;
}

let activeSchemeId='akshara';
function setScheme(id){ if(!SCHEMES[id]) id='akshara'; activeSchemeId=id; ALL_TOKENS=buildTokens(id); return id; }
function transliterate(src){
  const tokens=tokenize(src);
  return {
    deva:renderIndic(tokens,'deva'),
    gujr:renderIndic(tokens,'gujr'),
    telu:renderIndic(tokens,'telu'),
    iast:renderIAST(tokens),
  };
}

global.Akshara={SCHEMES,setScheme,transliterate,buildGuide,get scheme(){return activeSchemeId;}};
})(window);
