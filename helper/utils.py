import re
from typing import Dict, List, Tuple
import unicodedata

class ScriptConverter:
    SCHEMES: Dict[str, Dict[str, Dict[str, str]]] = {
        'latin': {
            'ke': {
                'jawa': {
                    'virama': "꧀", 'pengapitAngka': "꧇", 'nglegena': {
                        "k": "ꦏ", "kh": "ꦏ꦳", "q": "ꦐ", "g": "ꦒ", "gh": "ꦒ꦳", "ng": "ꦔ", "c": "ꦕ", "j": "ꦗ", "z": "ꦗ꦳", "ny": "ꦚ", "th": "ꦛ", "dh": "ꦝ", "t": "ꦠ", "d": "ꦢ", "n": "ꦤ", "p": "ꦥ", "f": "ꦥ᳠", "b": "ꦧ", "m": "ꦩ", "y": "ꦪ", "r": "ꦫ", "l": "ꦭ", "w": "ꦮ", "v": "ꦮ᳠", "s": "ꦱ", "h": "ꦲ"
                    }, 'swara': {
                        "a": "ꦄ", "i": "ꦆ", "u": "ꦈ", "é": "ꦌ", "e": "ꦄꦼ", "eu": "ꦲꦼꦴ", "o": "ꦎ", "re": "ꦉ", "reu": "ꦉ᳠", "le": "ꦊ", "leu": "ꦋ"
                    }, 'mandaswara': {"y": "ꦾ", "r": "ꦿ"}, 'panyigeg': {"ng": "ꦁ", "h": "ꦃ", "r": "ꦂ"}, 'sandhanganSwara': {
                        "a": "", "i": "ꦶ", "u": "ꦸ", "é": "ꦺ", "e": "ꦼ", "eu": "ꦼ᳠", "o": "ꦺꦴ", "re": "ꦽ", "reu": "ꦽ᳠", "le": "꧀ꦭꦼ", "leu": "ꦭꦼ᳠"
                    }, 'pepadan': {"[.]": "꧉", "[,]": "꧈"}, 'angka': {
                        "0": "꧐", "1": "꧑", "2": "꧒", "3": "꧓", "4": "꧔", "5": "꧕", "6": "꧖", "7": "꧗", "8": "꧘", "9": "꧙"
                    }, 'lainnya': {}
                },
                'sunda': {
                    'virama': "᮪", 'pengapitAngka': "|", 'nglegena': {
                        "k": "ᮊ", "q": "ᮋ", "x": "ᮟ", "g": "ᮌ", "ng": "ᮍ", "c": "ᮎ", "j": "ᮏ", "z": "ᮐ", "ny": "ᮑ", "t": "ᮒ", "d": "ᮓ", "n": "ᮔ", "p": "ᮕ", "f": "ᮖ", "b": "ᮘ", "m": "ᮙ", "y": "ᮚ", "r": "ᮛ", "l": "ᮜ", "w": "ᮝ", "v": "ᮗ", "s": "ᮞ", "h": "ᮠ"
                    }, 'swara': {
                        "a": "ᮃ", "i": "ᮄ", "u": "ᮅ", "é": "ᮆ", "e": "ᮈ", "eu": "ᮉ", "o": "ᮇ", "reu": "ᮻ", "leu": "ᮼ"
                    }, 'mandaswara': {"y": "ᮡ", "r": "ᮢ", "l": "ᮣ"}, 'panyigeg': {"ng": "ᮀ", "h": "ᮂ", "r": "ᮁ"}, 'sandhanganSwara': {
                        "a": "", "i": "ᮤ", "u": "ᮥ", "é": "ᮦ", "e": "ᮨ", "eu": "ᮩ", "o": "ᮧ"
                    }, 'pepadan': {}, 'angka': {
                        "0": "᮰", "1": "᮱", "2": "᮲", "3": "᮳", "4": "᮴", "5": "᮵", "6": "᮶", "7": "᮷", "8": "᮸", "9": "᮹"
                    }, 'lainnya': {}
                },
                'batak': {
                    'virama': "᯲", 'pengapitAngka': "", 'nglegena': {
                        "k": "ᯃ", "q": "ᯂ", "g": "ᯎ", "ng": "ᯝ", "c": "ᯡ", "j": "ᯐ", "z": "ᯐ", "ny": "ᯠ", "t": "ᯖ", "d": "ᯑ", "n": "ᯉ", "nd": "ᯢ", "p": "ᯇ", "f": "ᯇ", "b": "ᯅ", "m": "ᯔ", "mb": "ᯣ", "y": "ᯛ", "r": "ᯒ", "l": "ᯞ", "w": "ᯋ", "v": "ᯇ", "s": "ᯘ", "h": "ᯂ"
                    }, 'swara': {
                        "a": "ᯀ", "i": "ᯤ", "u": "ᯥ"
                    }, 'mandaswara': {}, 'panyigeg': {"ng": "ᯰ", "h": "ᯱ"}, 'sandhanganSwara': {
                        "a": "", "i": "ᯪ", "u": "ᯮ", "é": "ᯩ", "e": "ᯧ", "o": "ᯬ"
                    }, 'pepadan': {}, 'angka': {}, 'lainnya': {}
                },
                'bali': {
                    'virama': "᭄", 'pengapitAngka': "", 'nglegena': {
                        "k": "ᬓ", "q": "ᬓ", "g": "ᬕ", "gh": "ᬖ", "ng": "ᬗ", "c": "ᬘ", "j": "ᬚ", "z": "ᬚ", "ny": "ᬜ", "dh": "ᬥ", "t": "ᬢ", "d": "ᬤ", "n": "ᬦ", "p": "ᬧ", "ph": "ᬨ", "f": "ᬧ᬴", "b": "ᬩ", "bh": "ᬪ", "m": "ᬫ", "y": "ᬬ", "r": "ᬭ", "l": "ᬮ", "w": "ᬯ", "v": "ᬧ", "s": "ᬲ", "h": "ᬳ"
                    }, 'swara': {
                        "a": "ᬅ", "i": "ᬇ", "u": "ᬳᬸ", "é": "ᬳᬾ", "e": "ᬳᬾ", "o": "ᬳᭀ", "re": "ᬋ", "le": "ᬍ"
                    }, 'mandaswara': {}, 'panyigeg': {"ng": "ᬂ", "h": "ᬄ", "r": "ᬃ"}, 'sandhanganSwara': {
                        "a": "", "ai": "ᬿ", "au": "ᭁ", "i": "ᬶ", "u": "ᬸ", "é": "ᬾ", "e": "ᭂ", "o": "ᭀ", "re": "ᬺ", "le": "ᬼ"
                    }, 'pepadan': {"[.]": "᭟", "[,]": "᭞"}, 'angka': {
                        "0": "᭐", "1": "᭑", "2": "᭒", "3": "᭓", "4": "᭔", "5": "᭕", "6": "᭖", "7": "᭗", "8": "᭘", "9": "᭙"
                    }, 'lainnya': {}
                },
                'rejang': {
                    'virama': "꥓", 'pengapitAngka': "", 'nglegena': {
                        "k": "ꤰ", "g": "ꤱ", "ng": "ꤲ", "c": "ꤹ", "j": "ꤺ", "ny": "ꤻ", "t": "ꤳ", "d": "ꤴ", "n": "ꤵ", "nd": "ꥄ", "p": "ꤶ", "b": "ꤷ", "m": "ꤸ", "mb": "ꥂ", "y": "ꤿ", "r": "ꤽ", "l": "ꤾ", "w": "ꥀ", "s": "ꤼ", "h": "ꥁ"
                    }, 'swara': {
                        "a": "ꥆ", "i": "", "u": "", "é": "", "e": "", "eu": "", "o": "", "re": ""
                    }, 'mandaswara': {}, 'panyigeg': {"n": "ꥐ", "ng": "ꥏ", "h": "ꥒ", "r": "ꥑ"}, 'sandhanganSwara': {
                        "a": "", "ai": "ꥊ", "au": "ꥌ", "i": "ꥇ", "u": "ꥈ", "é": "ꥎ", "e": "ꥉ", "eu": "ꥍ", "o": "ꥋ"
                    }, 'pepadan': {}, 'angka': {}, 'lainnya': {}
                },
                'kawi': {
                    'virama': "𑽁", 'pengapitAngka': "𑼃", 'nglegena': {
                        "k": "𑼒", "kh": "𑼓", "q": "𑼒𑽋", "x": "𑼒", "g": "𑼔", "gh": "𑼕", "ng": "𑼖", "c": "𑼗", "j": "𑼙", "z": "𑼙𑽋", "ny": "𑼛", "th": "𑼝", "dh": "𑼟", "t": "𑼡", "d": "𑼣", "n": "𑼠", "p": "𑼦", "ph": "𑼧", "f": "𑼦𑽋", "b": "𑼨", "bh": "𑼩", "m": "𑼪", "y": "𑼫", "r": "𑼬", "l": "𑼭", "w": "𑼮", "v": "𑼮𑽋", "s": "𑼱", "h": "𑼲"
                    }, 'swara': {
                        "a": "𑼄", "i": "𑼆", "u": "𑼈", "é": "𑼎", "e": "𑼄𑽀", "eu": "𑼄𑽀", "o": "𑼐"
                    }, 'mandaswara': {"r": "𑼊", "l": "𑼌"}, 'panyigeg': {"m": "𑼀", "ng": "𑼁", "h": "𑼃", "r": "𑼺"}, 'sandhanganSwara': {
                        "a": "", "ai": "𑼿", "i": "𑼶", "u": "𑼸", "é": "𑼾", "e": "𑽀", "eu": "𑽀", "o": "𑼾𑼴", "re": "𑼺"
                    }, 'pepadan': {"[.]": "𑽉"}, 'angka': {
                        "0": "𑽐", "1": "𑽑", "2": "𑽒", "3": "𑽓", "4": "𑽔", "5": "𑽕", "6": "𑽖", "7": "𑽗", "8": "𑽘", "9": "𑽙"
                    }, 'lainnya': {}
                },
                'pegon': {
                    'virama': "ْ", 'pengapitAngka': "", 'nglegena': {
                        "k": "ك", "kh": "خ", "q": "ق", "x": "خ", "g": "ڮ", "gh": "غ", "ng": "ڠ", "c": "چ", "j": "ج", "z": "ز", "ny": "ۑ", "th": "ث", "dh": "ض", "t": "ت", "d": "د", "n": "ن", "p": "ڤ", "f": "ف", "b": "ب", "m": "م", "y": "ي", "r": "ر", "l": "ل", "w": "و", "v": "ڤ", "s": "س", "sy": "ش", "h": "ح"
                    }, 'swara': {
                        "'a": "ع", "a": "اَ", "i": "اِ", "u": "اُ", "é": "اَيْ", "e": "اࢗ", "eu": "اࢗ‌", "o": "اَوْ"
                    }, 'mandaswara': {}, 'panyigeg': {}, 'sandhanganSwara': {
                        "a": "ا", "i": "ي", "u": "و", "é": "َيْ", "e": "ࢗ", "eu": "ࢗ‌", "o": "َوْ"
                    }, 'pepadan': {"[?]": "؟", ";": "؛", "%": "٪", "[(]": "﴿", "[)]": "﴾"}, 'angka': {
                        "0": "٠", "1": "١", "2": "٢", "3": "٣", "4": "٤", "5": "٥", "6": "٦", "7": "٧", "8": "٨", "9": "٩"
                    }, 'lainnya': {}
                }
            }
        }
    }

    @staticmethod
    def _strip_diacritics(text: str) -> str:
        normalized_text = unicodedata.normalize('NFD', text)
        stripped_text = ''.join(
            char for char in normalized_text
            if unicodedata.category(char) != 'Mn'
        )
        return stripped_text

    @staticmethod
    def _sort_array(a: List[str]) -> List[str]:
        return sorted(a, key=len, reverse=True)

    @staticmethod
    def _array_to_regex(a: List[str]) -> str:
        return "|".join(a)

    @staticmethod
    def _reg_ex_backslash(a: str) -> str:
        if a in "[]().\\+-":
            return "\\" + a
        return a

    @staticmethod
    def _make_regex(scheme_part: dict) -> dict:
        res = {}
        for key, val in scheme_part.items():
            arr = [ScriptConverter._reg_ex_backslash(k) for k in val.keys()]
            arr = ScriptConverter._sort_array(arr)
            res[key] = ScriptConverter._array_to_regex(arr)
        return res

    @staticmethod
    def transliterate_roman(text: str, scheme_name: str) -> str:
        scheme = ScriptConverter.SCHEMES.get('latin', {}).get('ke', {}).get(scheme_name)
        if not scheme:
            return text

        if scheme_name != 'jawa':
            text = ScriptConverter._strip_diacritics(text)

        obj_regex = ScriptConverter._make_regex({
            'nglegena': scheme['nglegena'],
            'mandaswara': scheme.get('mandaswara', {}),
            'swara': scheme['swara'],
            'panyigeg': scheme.get('panyigeg', {}),
            'sandhanganSwara': scheme['sandhanganSwara'],
        })

        def sigeg(c):
            panyigeg = scheme.get('panyigeg', {})
            if c in panyigeg:
                return panyigeg[c]
            return scheme['nglegena'].get(c, c) + scheme['virama']

        PATT_KRVK = 1
        PATT_KRV = 2
        PATT_KVK = 3
        PATT_KV = 4
        PATT_VK = 5
        PATT_V = 6
        PATT_O = 0

        i_str = text.lower()

        if scheme_name == 'jawa':
            i_str = i_str.replace('è', 'é').replace('ě', 'e').replace('ê', 'e')
            i_str = re.sub(r'([ié])([aiueéo])', r'\1y\2', i_str)
            i_str = re.sub(r'([u])([aieéo])', r'\1w\2', i_str)
            i_str = re.sub(r'([o])([aieé])', r'\1w\2', i_str)
            i_str = re.sub(r'r([ryl])', r'r \1', i_str)
            i_str = re.sub(r'l([r])', r'l \1', i_str)
            i_str = re.sub(r'n([cj])', r'ny\1', i_str)

        ng_pat = obj_regex.get('nglegena', '')
        man_pat = obj_regex.get('mandaswara', '')
        sw_pat = obj_regex.get('swara', '')
        pan_pat = obj_regex.get('panyigeg', '')

        c1_group = f'({ng_pat})?' if ng_pat else '()?'
        r_group = f'({man_pat})?' if man_pat else '()?'
        v_group = f'({sw_pat})' if sw_pat else '()'
        c2_group = f'({ng_pat}|{pan_pat})?' if (ng_pat and pan_pat) else (f'({ng_pat})?' if ng_pat else '()?')
        vr_group = f'({man_pat}|{sw_pat})?' if (man_pat and sw_pat) else (f'({sw_pat})?' if sw_pat else '()?')

        SYLLABLE = f'^{c1_group}{r_group}{v_group}{c2_group}{vr_group}'

        c_only_pat = f'^({ng_pat}|{pan_pat})' if (ng_pat and pan_pat) else (f'^({ng_pat})' if ng_pat else None)

        o_str = ''
        i_length = len(i_str)
        idx = 0

        while idx < i_length:
            cur_idx = idx
            suku = ''
            aksara = ''

            m = re.match(SYLLABLE, i_str[idx:])
            if m and m.group(0):
                mC1 = m.group(1)
                mR = m.group(2)
                mV = m.group(3)
                mC2 = m.group(4)
                mVR = m.group(5)

                if mC1:
                    if mC2:
                        if mR:
                            pattern = PATT_KRVK if not mVR else PATT_KRV
                        else:
                            pattern = PATT_KVK if not mVR else PATT_KV
                    else:
                        pattern = PATT_KRV if mR else PATT_KV
                else:
                    if mC2:
                        pattern = PATT_V if mVR else PATT_VK
                    else:
                        pattern = PATT_V

                if pattern == PATT_KRVK:
                    suku = mC1 + (mR or '') + mV + mC2
                    aksara = (scheme['nglegena'].get(mC1, '') +
                              scheme.get('mandaswara', {}).get(mR, '') +
                              scheme['sandhanganSwara'].get(mV, '') +
                              sigeg(mC2))
                elif pattern == PATT_KRV:
                    suku = mC1 + (mR or '') + mV
                    aksara = (scheme['nglegena'].get(mC1, '') +
                              scheme.get('mandaswara', {}).get(mR, '') +
                              scheme['sandhanganSwara'].get(mV, ''))
                elif pattern == PATT_KVK:
                    suku = mC1 + mV + mC2
                    combined = mC1 + mV
                    if combined in scheme['swara']:
                        aksara = scheme['swara'][combined] + sigeg(mC2)
                    else:
                        aksara = (scheme['nglegena'].get(mC1, '') +
                                  scheme['sandhanganSwara'].get(mV, '') +
                                  sigeg(mC2))
                elif pattern == PATT_KV:
                    suku = mC1 + mV
                    combined = mC1 + mV
                    if combined in scheme['swara']:
                        aksara = scheme['swara'][combined]
                    else:
                        aksara = (scheme['nglegena'].get(mC1, '') +
                                  scheme['sandhanganSwara'].get(mV, ''))
                elif pattern == PATT_VK:
                    suku = mV + mC2
                    aksara = scheme['swara'].get(mV, '') + sigeg(mC2)
                else:
                    suku = mV
                    aksara = scheme['swara'].get(mV, '')

                o_str += aksara

            else:
                matched = False
                if c_only_pat:
                    m2 = re.match(c_only_pat, i_str[idx:])
                    if m2 and m2.group(0):
                        p1 = m2.group(1)
                        suku = p1
                        aksara = scheme['nglegena'].get(p1, scheme.get('panyigeg', {}).get(p1, p1)) + scheme['virama']
                        o_str += aksara
                        matched = True

                if not matched:
                    m3 = re.match(r'^([0-9]+)', i_str[idx:])
                    if m3 and scheme_name in ['jawa', 'sunda', 'bali', 'kawi', 'pegon']:
                        num_str = m3.group(1)
                        suku = num_str
                        aksara = scheme['pengapitAngka']
                        for digit in num_str:
                            aksara += scheme['angka'].get(digit, digit)
                        aksara += scheme['pengapitAngka']
                        o_str += aksara
                    else:
                        suku = i_str[idx]
                        o_str += suku

            if suku:
                idx += len(suku)
            else:
                idx += 1

        if scheme_name == 'jawa':
            o_str = re.sub(r'[^\S\n]+', '', o_str)

        for key, val in scheme.get('pepadan', {}).items():
            o_str = re.sub(key, val, o_str)

        if scheme_name == 'jawa':
            o_str = o_str.replace("꧀꧈", "꧀\u200C")
            o_str = o_str.replace("꧀꧉", "꧀꧈")

        return o_str

    @staticmethod
    def convert_to_script(text: str, scheme_name: str = 'jawa') -> str:
        return ScriptConverter.transliterate_roman(text, scheme_name=scheme_name)