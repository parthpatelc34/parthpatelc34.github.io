/* Akshara transliteration engine: schemes, tokenizer, renderers and typing-guide builder. Shared by /typing/ and /typing/mobile/. */
(function(global){
'use strict';
// ── Scheme Definitions ──
// Each scheme: { name, desc, vowels, consonants, specials }
// Token format: [input, type, deva_codepoint, iast_string]
// Types: v=vowel, c=consonant, cn=consonant+nukta, s=special, nas=nasalization, sym=symbol, p=punctuation, cap=capitalize, d=digit

const SCHEMES = {};

// ── Akshara (custom) ──
SCHEMES.akshara = {
  name: 'Akshara',
  desc: 'Custom intuitive scheme. Capitals = retroflex/long. # capitalizes in IAST. (.) for nukta. {} for Vedic/manuscript.',
  guideCategories: ['Core','Extended','Vedic & Marks','Manuscript'],
  vowels: [
    // Core vowels
    ['(OM)','sym',0x0950,'oṃ',true],['(E)','v',0x090D,'æ',true],['(O)','v',0x0911,'ô',true],
    ['-R','v',0x0960,'ṝ'],['-L','v',0x0961,'ḹ'],['-r','v',0x090B,'ṛ'],['-l','v',0x090C,'ḷ'],
    ['ai','v',0x0910,'ai'],['au','v',0x0914,'au'],
    ['A','v',0x0906,'ā'],['I','v',0x0908,'ī'],['U','v',0x090A,'ū'],
    ['e','v',0x090F,'e'],['o','v',0x0913,'o'],['a','v',0x0905,'a'],['i','v',0x0907,'i'],['u','v',0x0909,'u'],
    // Extended vowels (Dravidian, Kashmiri, Marathi)
    ['(UUE)','v',0x0977,'ŭ̄',true],['(OOE)','v',0x0974,'ȫ',true],
    ['(EE)','v',0x0955,'ǣ',true],['(UE)','v',0x0976,'ŭ',true],
    ['(OE)','v',0x0973,'ö',true],['(AW)','v',0x0975,'aw',true],
    ['(A)','v',0x0972,'æ',true],['(a)','v',0x0904,'ă',true],
    ['(e)','v',0x090E,'ĕ',true],['(o)','v',0x0912,'ŏ',true],
    ['(ay)','v',0xA8FE,'ay',true],
    // Jain Om
    ['(JOM)','sym',0xA8FD,'oṃ',true],
  ],
  consonants: [
    // Nukta consonants (Perso-Arabic)
    ['kh(.)','cn',0x0916,'x'],['jh(.)','cn',0x091D,'ž'],['Dh(.)','cn',0x0922,'r̤h'],['ph(.)','cn',0x092B,'f'],
    ['k(.)','cn',0x0915,'q'],['g(.)','cn',0x0917,'ġ'],['j(.)','cn',0x091C,'z'],['D(.)','cn',0x0921,'r̤'],
    // Additional nukta consonants
    ['zh(.)','c',0x0979,'ž',true],['n(.)','cn',0x0928,'ṉ'],['r(.)','cn',0x0930,'ṟ'],['L(.)','cn',0x0933,'ḻ'],['y(.)','cn',0x092F,'ẏ'],
    // Core consonants
    ['kh','c',0x0916,'kh'],['gh','c',0x0918,'gh'],['Ch','c',0x091B,'ch'],['ch','c',0x091A,'c'],
    ['jh','c',0x091D,'jh'],['Th','c',0x0920,'ṭh'],['Dh','c',0x0922,'ḍh'],['th','c',0x0925,'th'],
    ['dh','c',0x0927,'dh'],['ph','c',0x092B,'ph'],['bh','c',0x092D,'bh'],['sh','c',0x0936,'ś'],['Sh','c',0x0937,'ṣ'],
    ['G','c',0x0919,'ṅ'],['J','c',0x091E,'ñ'],['T','c',0x091F,'ṭ'],['D','c',0x0921,'ḍ'],['N','c',0x0923,'ṇ'],['L','c',0x0933,'ḻ'],
    ['k','c',0x0915,'k'],['g','c',0x0917,'g'],['j','c',0x091C,'j'],['t','c',0x0924,'t'],['d','c',0x0926,'d'],
    ['n','c',0x0928,'n'],['p','c',0x092A,'p'],['b','c',0x092C,'b'],['m','c',0x092E,'m'],
    ['y','c',0x092F,'y'],['r','c',0x0930,'r'],['l','c',0x0932,'l'],['v','c',0x0935,'v'],
    ['s','c',0x0938,'s'],['h','c',0x0939,'h'],
    // Sindhi implosives (Devanagari-exclusive)
    ['g(g)','c',0x097B,'g̱',true],['j(j)','c',0x097C,'j̱',true],['D(D)','c',0x097E,'ḍ̱',true],['b(b)','c',0x097F,'ḇ',true],
    // Marwari (Devanagari-exclusive)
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
    // Vedic accents
    ['(/)','s',0x0951,'\u0301',true],['(\\)','s',0x0952,'\u0331',true],
    ['(`)','s',0x0953,'\u0300',true],['(~)','s',0x0954,'\u0301',true],
    // Additional marks & punctuation
    ['(&)','p',0x0970,'.',true],['(..)','p',0x0971,'·',true],
    ['(?)','p',0x097D,'ʔ',true],
    // Extended candrabindu variants
    ['(MM+)','s',0xA8F2,'m\u0310+',true],['(MM-)','s',0xA8F3,'m\u0310-',true],['(MM=)','s',0xA8F4,'m\u0310=',true],
    ['(MM2)','s',0xA8F5,'m\u03102',true],['(MM3)','s',0xA8F6,'m\u03103',true],["(MM')",'s',0xA8F7,"m\u0310'",true],
    // Manuscript punctuation
    ['(siddham)','p',0xA8FC,'⊕',true],['(*)','p',0xA8F8,'✿',true],['(_)','p',0xA8F9,'_',true],
    ['(^)','p',0xA8FA,'^',true],['(=)','p',0xA8FB,'=',true],
    // Sāmaveda combining digits (superscript numerals)
    ['{s0}','dx',0xA8E0,'⁰'],['{s1}','dx',0xA8E1,'¹'],['{s2}','dx',0xA8E2,'²'],['{s3}','dx',0xA8E3,'³'],
    ['{s4}','dx',0xA8E4,'⁴'],['{s5}','dx',0xA8E5,'⁵'],['{s6}','dx',0xA8E6,'⁶'],['{s7}','dx',0xA8E7,'⁷'],
    ['{s8}','dx',0xA8E8,'⁸'],['{s9}','dx',0xA8E9,'⁹'],
    // Sāmaveda combining letters (modifier letters)
    ["{sa}",'dx',0xA8EA,'ᵃ'],["{su}",'dx',0xA8EB,'ᵘ'],["{sk}",'dx',0xA8EC,'ᵏ'],["{sn}",'dx',0xA8ED,'ⁿ'],
    ["{sp}",'dx',0xA8EE,'ᵖ'],["{sr}",'dx',0xA8EF,'ʳ'],["{sv}",'dx',0xA8F0,'ᵛⁱ'],["{s'}",'dx',0xA8F1,'ˈ'],
    // ── Vedic Extensions (U+1CD0–U+1CFF) ──
    // Sāmaveda tone marks
    ['{vK}','dx',0x1CD0,'ꜛ'],['{vS}','dx',0x1CD1,'ꜜ'],['{vP}','dx',0x1CD2,'∼'],
    // Sāmaveda breathing mark
    ['{nih}','dx',0x1CD3,'‖ᵖ'],
    // Yajurvedic svarita marks
    ['{yKs}','dx',0x1CD9,'˱'],['{yM}','dx',0x1CD4,'˗'],['{yA}','dx',0x1CD5,'ˬ'],
    ['{yI}','dx',0x1CD6,'˯'],['{yK}','dx',0x1CD7,'˰'],['{yC}','dx',0x1CD8,'˘'],
    // General Vedic tone marks
    ['{v2}','dx',0x1CDA,'ˊˊ'],['{v3}','dx',0x1CDB,'ˊˊˊ'],
    ['{v...}','dx',0x1CDF,'...'],['{v..}','dx',0x1CDE,'..'],['{v.}','dx',0x1CDD,'.'],
    ['{vAn}','dx',0x1CDC,'ˍ'],
    // Rigvedic / Atharvavedic
    ['{rK}','dx',0x1CE0,'ˊ̑'],['{aS}','dx',0x1CE1,'ˊ˅'],
    // Visarga diacritics
    ['{hUr}','dx',0x1CE4,'ḥ↖'],['{hAr}','dx',0x1CE6,'ḥ↙'],['{hUt}','dx',0x1CE7,'ḥ↗̆'],['{hAt}','dx',0x1CE8,'ḥ↘̆'],
    ['{hS}','dx',0x1CE2,'ḥ́'],['{hU}','dx',0x1CE3,'ḥ↗'],['{hA}','dx',0x1CE5,'ḥ↘'],
    // Anusvāra variants
    ['{M2a}','dx',0x1CFA,'ṃṃ̊'],['{Mvt}','dx',0x1CEC,'ṃ̤̆'],
    ['{Ma}','dx',0x1CE9,'ṃ̊'],['{Mb}','dx',0x1CEA,'ṃ̥'],['{Mv}','dx',0x1CEB,'ṃ̤'],
    ['{Mt}','dx',0x1CED,'ṃ˜'],['{M6}','dx',0x1CEE,'ṃ⁺'],['{Ml}','dx',0x1CEF,'ṃ→'],
    ['{Mr}','dx',0x1CF0,'ṃ˒'],['{Mu}','dx',0x1CF1,'ṃ⇔'],
    // Ardhavisarga
    ['{ahr}','dx',0x1CF3,'H̱'],['{ah}','dx',0x1CF2,'H̱'],
    // Additional Vedic signs
    ['{yCa}','dx',0x1CF4,'˘ᵃ'],
    ['{jm}','dx',0x1CF5,'H̱ᵏ'],['{up}','dx',0x1CF6,'H̱ᵖ'],
    ['{at}','dx',0x1CF7,'⟋'],
    ['{jr2}','dx',0x1CF9,'°°'],['{jr}','dx',0x1CF8,'°'],
    // Devanagari Extended-A (manuscript bhale signs)
    ['{hm}','dx',0x11B00,'☐'],['{hm+}','dx',0x11B01,'☐+'],['{bh1}','dx',0x11B02,'bh1'],['{bh2}','dx',0x11B03,'bh2'],
    ['{bh3}','dx',0x11B04,'bh3'],['{bh4}','dx',0x11B05,'bh4'],['{bh5}','dx',0x11B06,'bh5'],
    ['{bh9}','dx',0x11B07,'bh9'],['{bh9r}','dx',0x11B08,'bh9r'],['{md}','dx',0x11B09,'md'],
    // Gujarati-specific (Perso-Arabic marks & Rupee) — type 'gx': [input, 'gx', gujaratiCP, iast, devaFallback, teluguFallback]
    ['{Rs}','gx',0x0AF1,'₹','₹','₹'],
    ['{gSk}','gx',0x0AFA,'˚','\u094D','\u0C4D'],
    ['{gSh}','gx',0x0AFB,'ˑ','\u0651','\u0651'],
    ['{gMd}','gx',0x0AFC,'˜','\u0653','\u0653'],
    ['{g3n}','gx',0x0AFD,'⫶','\u20DB','\u20DB'],
    ['{g1n}','gx',0x0AFE,'°','\u030A','\u030A'],
    ['{g2n}','gx',0x0AFF,'°°','\u030A\u030A','\u030A\u030A'],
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
  0x0904:null,0x0972:null,0x0973:0x093A,0x0974:0x093B,0x0975:0x094F,
  0x0976:0x0956,0x0977:0x0957,0x0955:0x0955,0xA8FE:0xA8FF,
};
const VIRAMA=0x094D, NUKTA=0x093C, DEVA_DIGIT=0x0966;

let ALL_TOKENS = buildTokens('akshara');
function buildTokens(schemeId) {
  const s = SCHEMES[schemeId];
  const all = [...s.vowels, ...s.consonants, ...s.specials];
  all.sort((a,b) => b[0].length - a[0].length);
  return all;
}

function tokenize(src) {
  const scheme = SCHEMES[activeSchemeId];
  const tokens = [];
  let i = 0;
  while (i < src.length) {
    if (scheme.hasDigits && src[i]>='0' && src[i]<='9') {
      tokens.push([src[i],'d',parseInt(src[i]),src[i]]);
      i++; continue;
    }
    let matched = false;
    for (const tok of ALL_TOKENS) {
      if (src.substring(i,i+tok[0].length) === tok[0]) {
        tokens.push(tok); i+=tok[0].length; matched=true; break;
      }
    }
    if (!matched) { tokens.push([src[i],'o',src.charCodeAt(i),src[i]]); i++; }
  }
  return tokens;
}

// Known-invalid dep vowel sign offsets (sign+offset produces unassigned codepoint)
const INVALID_DEP_SIGNS = new Set([
  // Telugu: candra E/O signs don't exist
  0x0945+0x0300, 0x0949+0x0300,
  // Gujarati: short E/O signs don't exist
  0x0946+0x0180, 0x094A+0x0180,
  // Gujarati: Kashmiri signs don't exist
  0x093A+0x0180, 0x093B+0x0180, 0x094F+0x0180, 0x0956+0x0180, 0x0957+0x0180,
  // Telugu: Kashmiri/extended signs don't exist
  0x093A+0x0300, 0x093B+0x0300, 0x094E+0x0300, 0x094F+0x0300,
  0x0955+0x0300, 0x0956+0x0300, 0x0957+0x0300,
]);

function renderIndic(tokens, offset) {
  let out='';
  for (let i=0;i<tokens.length;i++) {
    const [,type,cp,,devaOnly]=tokens[i];
    const off = devaOnly ? 0 : offset;
    if (type==='c'||type==='cn'||type==='cdx') {
      out+=String.fromCodePoint(cp + (type==='cdx'?0:off));
      if (type==='cn') out+=String.fromCodePoint(NUKTA+off);
      if (i+1<tokens.length&&tokens[i+1][1]==='v') {
        const vcp=tokens[i+1][2];
        const vOff=tokens[i+1][4]?0:off;
        const sign=DEP_VOWEL_SIGN[vcp];
        if (sign!==null&&sign!==undefined) {
          const sOff=tokens[i+1][4]?0:off;
          out+=String.fromCodePoint(INVALID_DEP_SIGNS.has(sign+sOff)?sign:sign+sOff);
        }
        i++;
      } else { out+=String.fromCodePoint(VIRAMA+off); }
    } else if (type==='v') { out+=String.fromCodePoint(cp+off); }
    else if (type==='nas') { out+=String.fromCodePoint(cp+off); }
    else if (type==='s') { out+=String.fromCodePoint(cp+(devaOnly?0:offset)); }
    else if (type==='sym') { out+=String.fromCodePoint(cp+(devaOnly?0:offset)); }
    else if (type==='dx') { out+=String.fromCodePoint(cp); }
    else if (type==='gx') {
      if(offset===0x0180) out+=String.fromCodePoint(cp);
      else if(offset===0x0300) out+=(tokens[i][5]||tokens[i][4]);
      else out+=(tokens[i][4]||String.fromCodePoint(cp));
    }
    else if (type==='d') { out+=String.fromCodePoint(DEVA_DIGIT+offset+cp); }
    else if (type==='p') { if(cp>0){const pOff=(cp===0x0964||cp===0x0965)?0:(devaOnly?0:offset);out+=String.fromCodePoint(cp+pOff);}else out+=tokens[i][3]; }
    else if (type==='cap') {}
    else { out+=String.fromCodePoint(cp); }
  }
  return out;
}

function renderIAST(tokens) {
  let out='',cap=false;
  for (let i=0;i<tokens.length;i++) {
    const [,type,cp,iast]=tokens[i];
    if (type==='cap'){cap=true;continue;}
    if (type==='nas'){out+='\u0303';continue;}
    if (type==='d'){out+=iast;continue;}
    let s=iast;
    if (cap&&s.length>0){s=s[0].toUpperCase()+s.slice(1);cap=false;}
    out+=s;
  }
  return out;
}

const OFFSET={deva:0,gujr:0x0180,telu:0x0300};
// Combining marks need a dotted circle base to display properly
const COMBINING_RANGES = [[0x0900,0x0902],[0x093A,0x093C],[0x0941,0x0948],[0x094D,0x094D],
  [0x0951,0x0957],[0x0962,0x0963],[0xA8E0,0xA8F1],[0xA8FF,0xA8FF],
  [0x1CD0,0x1CE8],[0x1CED,0x1CED],[0x1CF4,0x1CF4],[0x1CF7,0x1CF9],
  [0x0AFA,0x0AFF]];
function isCombining(cp) { return COMBINING_RANGES.some(([lo,hi])=>cp>=lo&&cp<=hi); }

function makeTable(rows) {
  let h='<table class="scheme-table"><tr><th>Input</th><th>IAST</th><th>Devanāgarī</th></tr>';
  for (const r of rows) {
    if (typeof r === 'string') { h+=`<tr><td colspan="3" class="scheme-section">${r}</td></tr>`; continue; }
    const inp=r[0].replace(/</g,'&lt;').replace(/>/g,'&gt;');
    let iast=r[3]||'';
    if(r[1]==='nas') iast='◌̃ (tilde)';
    let deva='';
    try {
      if(r[1]==='dx') deva=(isCombining(r[2])?'◌':'')+String.fromCodePoint(r[2]);
      else if(r[1]==='v'||r[1]==='sym') deva=String.fromCodePoint(r[2]);
      else if(r[1]==='c') deva=String.fromCodePoint(r[2]);
      else if(r[1]==='cn') deva=String.fromCodePoint(r[2])+String.fromCodePoint(0x093C);
      else if(r[1]==='s'||r[1]==='nas') deva=(isCombining(r[2])?'◌':'')+String.fromCodePoint(r[2]);
      else if(r[1]==='p'&&r[2]>0) deva=String.fromCodePoint(r[2]);
      else if(r[1]==='p') deva=r[3];
      else if(r[1]==='gx') deva='◌'+String.fromCodePoint(r[2])+' (ગુજ)  ◌'+(r[4]||'')+ ' (fallback)';
      else if(r[1]==='cap') { iast='#→Capitalize'; deva='—'; }
    } catch(e) { deva='?'; }
    h+=`<tr><td>${inp}</td><td>${iast}</td><td>${deva}</td></tr>`;
  }
  h+='</table>';
  return h;
}

function dedup(arr) {
  const seen=new Set(); return arr.filter(t=>{if(typeof t==='string')return true;const k=t[2]+'-'+t[1];if(seen.has(k))return false;seen.add(k);return true;});
}
// Typing guide for a scheme: { title, desc, tabs:[{id,label,html}] }. One tab for flat schemes.
function buildGuide(schemeId) {
  const s=SCHEMES[schemeId];
  const out={title:s.name+' Typing Guide',desc:s.desc,tabs:[]};

  if (schemeId==='akshara') {
    const coreV=s.vowels.filter(t=>!t[4]&&t[1]!=='sym');
    const coreSym=s.vowels.filter(t=>!t[4]&&t[1]==='sym');
    const coreC=s.consonants.filter(t=>!t[4]&&t[1]!=='cn');
    const coreNukta=s.consonants.filter(t=>!t[4]&&t[1]==='cn');
    const coreS=s.specials.filter(t=>{return !t[4]&&t[1]!=="dx"&&!t[0].startsWith("{")&&!t[0].startsWith("(MM")&&t[0]!=="(&)"&&t[0]!=="(..)"&&t[0]!=="(?)"&&t[0]!=="(/)" && t[0]!=="(\\\\)"&&t[0]!=="(`)"&&t[0]!=="(~)";});

    const coreRows=dedup(['Vowels',...coreV,...coreSym,'Gutturals',
      ...coreC.filter(t=>[0x0915,0x0916,0x0917,0x0918,0x0919].includes(t[2])),
      'Palatals',...coreC.filter(t=>[0x091A,0x091B,0x091C,0x091D,0x091E].includes(t[2])),
      'Retroflexes',...coreC.filter(t=>[0x091F,0x0920,0x0921,0x0922,0x0923].includes(t[2])),
      'Dentals',...coreC.filter(t=>[0x0924,0x0925,0x0926,0x0927,0x0928].includes(t[2])),
      'Labials',...coreC.filter(t=>[0x092A,0x092B,0x092C,0x092D,0x092E].includes(t[2])),
      'Semivowels & Sibilants',...coreC.filter(t=>[0x092F,0x0930,0x0932,0x0933,0x0935,0x0936,0x0937,0x0938,0x0939].includes(t[2])),
      'Nukta (Perso-Arabic)',...coreNukta,
      'Marks & Punctuation',...coreS]);

    const extV=s.vowels.filter(t=>t[4]);
    const extC=s.consonants.filter(t=>t[4]);
    const gujMarks=s.specials.filter(t=>t[1]==='gx');
    const extRows=dedup(['Extended Vowels (Dravidian, Kashmiri, Marathi)',...extV,
      'Additional Consonants (Nukta)',...extC.filter(t=>t[1]==='cn'),
      'Sindhi Implosives',...extC.filter(t=>t[1]==='c'&&[0x097B,0x097C,0x097E,0x097F].includes(t[2])),
      'Marwari',...extC.filter(t=>[0x0978,0x097A].includes(t[2])),
      'Gujarati-Specific (Perso-Arabic)',...gujMarks]);

    const vedicAccents=s.specials.filter(t=>{return t[0]==='(/)' || t[0]==='(\\)' || t[0]==='(`)' || t[0]==='(~)';});
    const extMark=s.specials.filter(t=>t[0].startsWith('(MM')&&t[4]);
    const extPunct=s.specials.filter(t=>['(&)','(..)','(?)'].includes(t[0]));
    const veVisarga=s.specials.filter(t=>/^\{h[SUAR]/.test(t[0]));
    const veAnusvara=s.specials.filter(t=>/^\{M[abvtl6ru2]/.test(t[0]));
    const veArdha=s.specials.filter(t=>t[0]==='{ah}'||t[0]==='{ahr}');

    const sharedRows=dedup([
      'Vedic Accents',...vedicAccents,
      'Inverted Candrabindu',...s.specials.filter(t=>t[0]==='MMMM'),
      'Extended Candrabindu Variants',...extMark,
      'General Tones',
      ...s.specials.filter(t=>['{v2}','{v3}','{vAn}','{v.}'].includes(t[0])),
      'Visarga Diacritics',...veVisarga,
      'Anusvāra Variants',...veAnusvara,
      'Ardhavisarga',...veArdha,
      'Jihvāmūlīya & Upadhmānīya',
      ...s.specials.filter(t=>['{jm}','{up}'].includes(t[0])),
      'Additional Punctuation',...extPunct]);

    const sama=s.specials.filter(t=>t[0].startsWith('{s'));
    const samaRows=dedup([
      'Combining Digits (Svara Notation)',...sama.filter(t=>/\{s\d\}/.test(t[0])),
      'Combining Letters',...sama.filter(t=>!/\{s\d\}/.test(t[0])),
      'Tone Marks',...s.specials.filter(t=>['{vK}','{vS}','{vP}'].includes(t[0])),
      'Breathing Mark',...s.specials.filter(t=>t[0]==='{nih}'),
      'Jaiminiya Sāmaveda',...s.specials.filter(t=>['{jr}','{jr2}'].includes(t[0])),
      'Atikrama (Svara Skip)',...s.specials.filter(t=>t[0]==='{at}')]);

    const yajurRows=dedup([
      'Svarita Marks',
      ...s.specials.filter(t=>/^\{y[MAIKC]/.test(t[0])||t[0]==='{yKs}'),
      'Candra Above',...s.specials.filter(t=>t[0]==='{yCa}'),
      'Śatapatha Brāhmaṇa (Dots Below)',
      ...s.specials.filter(t=>['{v..}','{v...}'].includes(t[0]))]);

    const rgAtharvaRows=dedup([
      'Ṛgvedic',...s.specials.filter(t=>t[0]==='{rK}'),
      'Atharvavedic',...s.specials.filter(t=>t[0]==='{aS}')]);

    const bhale=s.specials.filter(t=>t[0].startsWith('{hm')||t[0].startsWith('{bh')||t[0]==='{md}');
    const msPunct=s.specials.filter(t=>['(siddham)','(*)','(_)','(^)','(=)'].includes(t[0]));
    const msRows=dedup(['Auspicious Signs (Bhale Mīṇḍu)',...bhale,'Manuscript Punctuation',...msPunct]);

    out.tabs=[
      {id:'core',label:'Core',html:makeTable(coreRows)},
      {id:'ext',label:'Extended',html:makeTable(extRows)},
      {id:'vedic',label:'Vedic',html:makeTable(sharedRows)},
      {id:'sama',label:'Sāmaveda',html:makeTable(samaRows)},
      {id:'yajur',label:'Yajurveda',html:makeTable(yajurRows)},
      {id:'rgatharva',label:'Ṛg & Atharva',html:makeTable(rgAtharvaRows)},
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
    out.tabs=[{id:'all',label:'All',html:makeTable(dedup(rows))}];
  }
  return out;
}

let activeSchemeId='akshara';
function setScheme(id){ if(!SCHEMES[id]) id='akshara'; activeSchemeId=id; ALL_TOKENS=buildTokens(id); return id; }
function transliterate(src){
  const tokens=tokenize(src);
  return {
    deva:renderIndic(tokens,OFFSET.deva),
    gujr:renderIndic(tokens,OFFSET.gujr),
    telu:renderIndic(tokens,OFFSET.telu),
    iast:renderIAST(tokens),
  };
}

global.Akshara={SCHEMES,setScheme,transliterate,buildGuide,get scheme(){return activeSchemeId;}};
})(window);
