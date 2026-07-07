"""
Custom Porter Stemmer
=====================
A from-scratch implementation of the Porter Stemming Algorithm (1980).
Based on the original paper by Martin F. Porter:
    "An algorithm for suffix stripping", Program, 14(3):130-137, 1980.

The algorithm works in 5 sequential steps, each stripping a specific class
of suffix from English words. A "measure" (m) counts the number of
vowel-consonant sequences in the stem — rules only apply when m >= threshold.

Usage:
    from custom_stemmer import CustomPorterStemmer
    ps = CustomPorterStemmer()
    print(ps.stem("running"))   # → "run"
    print(ps.stem("caresses"))  # → "caress"
    print(ps.stem("ponies"))    # → "poni"

This module is the training-time replacement for:
    from nltk.stem import PorterStemmer
used in Movie Recommender System.ipynb.
"""

class CustomPorterStemmer:
    """
    Custom implementation of the Porter Stemming Algorithm.
    Works on lowercase ASCII strings.
    """

    VOWELS = set("aeiou")

    # ── Low-level utilities ──────────────────────────────────────────────────

    def _is_consonant(self, word: str, i: int) -> bool:
        """True if word[i] is a consonant."""
        c = word[i]
        if c in self.VOWELS:
            return False
        if c == "y":
            # 'y' is a consonant only if preceded by a vowel
            return i == 0 or not self._is_consonant(word, i - 1)
        return True

    def _measure(self, stem: str) -> int:
        """
        Compute the measure m of a stem — the number of VC sequences.
        E.g.  TR → m=0, EE → m=0, TREE → m=1, TROUBLES → m=2
        """
        n = len(stem)
        m = 0
        i = 0
        # Skip leading consonant block
        while i < n and self._is_consonant(stem, i):
            i += 1
        while i < n:
            # skip vowel block
            while i < n and not self._is_consonant(stem, i):
                i += 1
            # skip consonant block — this counts as one VC pair
            if i < n:
                m += 1
                while i < n and self._is_consonant(stem, i):
                    i += 1
        return m

    def _contains_vowel(self, stem: str) -> bool:
        """True if the stem contains at least one vowel."""
        return any(not self._is_consonant(stem, i) for i in range(len(stem)))

    def _ends_double_consonant(self, word: str) -> bool:
        """True if word ends with a double consonant (e.g. -TT, -SS)."""
        n = len(word)
        return (n >= 2
                and word[-1] == word[-2]
                and self._is_consonant(word, n - 1))

    def _ends_cvc(self, word: str) -> bool:
        """
        True if word ends with consonant-vowel-consonant where the final
        consonant is not w, x, or y.  E.g. -WIL, -HOP.
        """
        n = len(word)
        if n < 3:
            return False
        return (self._is_consonant(word, n - 1)
                and not self._is_consonant(word, n - 2)
                and self._is_consonant(word, n - 3)
                and word[-1] not in ("w", "x", "y"))

    # ── Step helpers ─────────────────────────────────────────────────────────

    def _replace_suffix(self, word: str, suffix: str, replacement: str,
                        min_measure: int = 0) -> tuple:
        """
        If word ends with suffix and measure(stem) >= min_measure,
        return (True, stem+replacement), else (False, word).
        """
        if word.endswith(suffix):
            stem = word[: len(word) - len(suffix)]
            if self._measure(stem) > min_measure or (
                min_measure == 0 and self._contains_vowel(stem)
                if suffix in ("ed", "ing") else self._measure(stem) >= min_measure
            ):
                return True, stem + replacement
        return False, word

    # ── The 5 Steps ──────────────────────────────────────────────────────────

    def _step1a(self, word: str) -> str:
        """Remove plurals and -ed/-ing."""
        if word.endswith("sses"):
            return word[:-2]                    # caresses → caress
        if word.endswith("ies"):
            return word[:-2]                    # ponies   → poni
        if word.endswith("ss"):
            return word                         # caress   → caress
        if word.endswith("s") and not word.endswith("ss"):
            return word[:-1]                    # cats     → cat
        return word

    def _step1b(self, word: str) -> str:
        """Remove -eed, -ed, -ing."""
        if word.endswith("eed"):
            stem = word[:-3]
            if self._measure(stem) > 0:
                return word[:-1]                # agreed → agre  → agree
            return word

        for suffix in ("ed", "ing"):
            if word.endswith(suffix):
                stem = word[: len(word) - len(suffix)]
                if self._contains_vowel(stem):
                    word = stem
                    # Post-processing
                    for s2, r2 in [("at", "ate"), ("bl", "ble"), ("iz", "ize")]:
                        if word.endswith(s2):
                            return word + r2[2:]   # matting → mat → mate
                    if self._ends_double_consonant(word) and word[-1] not in "lsz":
                        return word[:-1]            # hopping → hop
                    if self._measure(word) == 1 and self._ends_cvc(word):
                        return word + "e"           # hop → hope
                    return word
        return word

    def _step1c(self, word: str) -> str:
        """Turn terminal y to i when preceded by a consonant (length guard >= 4)."""
        if (len(word) >= 4
                and word.endswith("y")
                and self._is_consonant(word, len(word) - 2)):
            return word[:-1] + "i"
        return word

    def _step2(self, word: str) -> str:
        """Map double suffixes to single ones."""
        suffixes = [
            ("ational", "ate"), ("tional", "tion"), ("enci", "ence"),
            ("anci", "ance"), ("izer", "ize"), ("abli", "able"),
            ("alli", "al"), ("entli", "ent"), ("eli", "e"),
            ("ousli", "ous"), ("ization", "ize"), ("ation", "ate"),
            ("ator", "ate"), ("alism", "al"), ("iveness", "ive"),
            ("fulness", "ful"), ("ousness", "ous"), ("aliti", "al"),
            ("iviti", "ive"), ("biliti", "ble"),
        ]
        for suffix, replacement in suffixes:
            if word.endswith(suffix):
                stem = word[: len(word) - len(suffix)]
                if self._measure(stem) > 0:
                    return stem + replacement
        return word

    def _step3(self, word: str) -> str:
        """Deal with -icate, -ative, etc."""
        suffixes = [
            ("icate", "ic"), ("ative", ""), ("alize", "al"),
            ("iciti", "ic"), ("ical", "ic"), ("ful", ""), ("ness", ""),
        ]
        for suffix, replacement in suffixes:
            if word.endswith(suffix):
                stem = word[: len(word) - len(suffix)]
                if self._measure(stem) > 0:
                    return stem + replacement
        return word

    def _step4(self, word: str) -> str:
        """Remove residual suffixes."""
        suffixes = [
            "al", "ance", "ence", "er", "ic", "able", "ible", "ant",
            "ement", "ment", "ent", "ion", "ou", "ism", "ate", "iti",
            "ous", "ive", "ize",
        ]
        for suffix in suffixes:
            if word.endswith(suffix):
                stem = word[: len(word) - len(suffix)]
                if suffix == "ion":
                    if self._measure(stem) > 1 and stem and stem[-1] in "st":
                        return stem
                elif self._measure(stem) > 1:
                    return stem
        return word

    def _step5a(self, word: str) -> str:
        """Remove a final -e if measure > 1, or measure == 1 and not ends_cvc."""
        if word.endswith("e"):
            stem = word[:-1]
            if self._measure(stem) > 1:
                return stem
            if self._measure(stem) == 1 and not self._ends_cvc(stem):
                return stem
        return word

    def _step5b(self, word: str) -> str:
        """Remove final double-l if measure > 1."""
        if word.endswith("ll") and self._measure(word[:-1]) > 1:
            return word[:-1]
        return word

    # ── Public API ───────────────────────────────────────────────────────────

    def stem(self, word: str) -> str:
        """
        Stem a single word using the 5-step Porter algorithm.
        Input is lowercased before processing.
        """
        word = word.lower().strip()
        if len(word) <= 2:
            return word  # Too short to stem

        word = self._step1a(word)
        word = self._step1b(word)
        word = self._step1c(word)
        word = self._step2(word)
        word = self._step3(word)
        word = self._step4(word)
        word = self._step5a(word)
        word = self._step5b(word)
        return word


# ── Convenience function matching NLTK's PorterStemmer API ──────────────────
_default_stemmer = CustomPorterStemmer()

def stems(text: str) -> str:
    """
    Stem every word in a space-separated string.
    Drop-in replacement for the notebook's stems() function.

    Example:
        stems("running quickly through") → "run quickli through"
    """
    return " ".join(_default_stemmer.stem(word) for word in text.split())


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    ps = CustomPorterStemmer()
    test_cases = [
        ("caresses", "caress"),
        ("ponies",   "poni"),
        ("cats",     "cat"),
        ("agreed",   "agre"),   # edge: eed
        ("plastered","plaster"),
        ("bled",     "bled"),
        ("motoring", "motor"),
        ("sing",     "sing"),
        ("troubles", "troubl"),
        ("happy",    "happi"),
        ("sky",      "sky"),
        ("relational", "relat"),
        ("conditional", "condit"),
        ("rational",   "ration"),
        ("valenci",    "valenc"),
        ("hopping",    "hop"),
        ("tanned",     "tan"),
        ("falling",    "fall"),
        ("hissing",    "hiss"),
        ("filing",     "file"),
        ("generalization", "gener"),
        ("electriciti",    "electr"),
        ("electrical",     "electr"),
        ("hopeful",        "hope"),
        ("goodness",       "good"),
        ("revival",        "reviv"),
        ("allowance",      "allow"),
        ("inference",      "infer"),
        ("airliner",       "airlin"),
    ]

    passed = 0
    for word, expected in test_cases:
        result = ps.stem(word)
        status = "PASS" if result == expected else "FAIL"
        if result == expected:
            passed += 1
        print(f"  {status}  stem('{word}') = '{result}'  (expected: '{expected}')")

    print(f"\n{passed}/{len(test_cases)} test cases passed.")
