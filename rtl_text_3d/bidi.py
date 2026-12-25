# SPDX-License-Identifier: GPL-3.0-or-later
"""Unicode Bidirectional Algorithm (UAX #9), standard library only.

Rule names in the comments (P2, X5a, W1, N0 ...) are the ones used in
https://www.unicode.org/reports/tr9/
"""

import unicodedata

MAX_DEPTH = 125

_ISOLATES = {"LRI", "RLI", "FSI"}
_EMBEDDINGS = {"LRE", "RLE", "LRO", "RLO"}
# Characters that rule X9 removes from the text.
_REMOVED = _EMBEDDINGS | {"PDF", "BN"}
_NEUTRAL = {"B", "S", "WS", "ON", "LRI", "RLI", "FSI", "PDI"}

_BRACKET_PAIRS = "()[]{}⁅⁆⁽⁾₍₎⌈⌉⌊⌋❨❩❪❫❬❭❮❯❰❱❲❳❴❵⟅⟆⟦⟧⟨⟩⟪⟫⟬⟭⟮⟯⦃⦄⦅⦆⦇⦈⦉⦊⦋⦌⦑⦒⦓⦔⦕⦖⦗⦘⧘⧙⧚⧛⧼⧽〈〉《》「」『』【】〔〕〖〗〘〙〚〛（）［］｛｝｟｠｢｣"
_OPENING = dict(zip(_BRACKET_PAIRS[::2], _BRACKET_PAIRS[1::2]))
_CLOSING = {close: open_ for open_, close in _OPENING.items()}

_MIRROR_PAIRS = _BRACKET_PAIRS + "<>«»‹›≤≥≦≧≨≩≪≫≮≯≰≱≲≳≺≻≼≽⊂⊃⊆⊇∈∋⩽⩾＜＞∉∌⊄⊅⊈⊉⊊⊋"
MIRROR = {}
for _a, _b in zip(_MIRROR_PAIRS[::2], _MIRROR_PAIRS[1::2]):
    MIRROR[_a] = _b
    MIRROR[_b] = _a


def _bidi_class(char):
    bidi_class = unicodedata.bidirectional(char)
    if bidi_class:
        return bidi_class
    # Unassigned code points take the default of the block they are in.
    code = ord(char)
    if 0x0600 <= code <= 0x07BF or 0x0860 <= code <= 0x08FF or 0xFB50 <= code <= 0xFDFF \
            or 0xFE70 <= code <= 0xFEFF or 0x1EE00 <= code <= 0x1EEFF:
        return "AL"
    if 0x0590 <= code <= 0x085F or 0xFB1D <= code <= 0xFB4F \
            or 0x10800 <= code <= 0x10FFF or 0x1E800 <= code <= 0x1EFFF:
        return "R"
    return "L"


def _match_isolates(classes):
    """BD9: map every isolate initiator to its PDI."""
    match = {}
    stack = []
    for i, cls in enumerate(classes):
        if cls in _ISOLATES:
            stack.append(i)
        elif cls == "PDI" and stack:
            match[stack.pop()] = i
    return match


def _first_strong(classes, match, start, end):
    """P2/P3: level of the first strong character, skipping isolates."""
    i = start
    while i < end:
        cls = classes[i]
        if cls == "L":
            return 0
        if cls in ("R", "AL"):
            return 1
        if cls in _ISOLATES:
            i = match.get(i, end)
        i += 1
    return None


def base_level(text):
    """Paragraph level: 1 for right-to-left, 0 for left-to-right, None if undecided."""
    classes = [_bidi_class(c) for c in text]
    return _first_strong(classes, _match_isolates(classes), 0, len(classes))


def _explicit_levels(classes, match, paragraph_level):
    """X1-X8. Returns the levels and the classes after directional overrides."""
    levels = []
    resolved = list(classes)
    stack = [(paragraph_level, None, False)]
    overflow_isolates = overflow_embeddings = valid_isolates = 0

    for i, cls in enumerate(classes):
        level, override, _ = stack[-1]

        if cls in _EMBEDDINGS or cls in _ISOLATES:
            isolate = cls in _ISOLATES
            levels.append(level)
            if isolate:
                if override:
                    resolved[i] = override
                if cls == "FSI":
                    strong = _first_strong(classes, match, i + 1, match.get(i, len(classes)))
                    cls = "RLI" if strong == 1 else "LRI"
            rtl = cls in ("RLE", "RLO", "RLI")
            new_level = (level + 1) | 1 if rtl else (level + 2) & ~1
            if new_level <= MAX_DEPTH and not overflow_isolates and not overflow_embeddings:
                if isolate:
                    valid_isolates += 1
                new_override = {"RLO": "R", "LRO": "L"}.get(cls)
                stack.append((new_level, new_override, isolate))
            elif isolate:
                overflow_isolates += 1
            elif not overflow_isolates:
                overflow_embeddings += 1

        elif cls == "PDI":
            if overflow_isolates:
                overflow_isolates -= 1
            elif valid_isolates:
                overflow_embeddings = 0
                while not stack[-1][2]:
                    stack.pop()
                stack.pop()
                valid_isolates -= 1
            level, override, _ = stack[-1]
            levels.append(level)
            if override:
                resolved[i] = override

        elif cls == "PDF":
            levels.append(level)
            if overflow_isolates:
                pass
            elif overflow_embeddings:
                overflow_embeddings -= 1
            elif not stack[-1][2] and len(stack) >= 2:
                stack.pop()

        elif cls == "B":
            levels.append(paragraph_level)

        else:
            levels.append(level)
            if override and cls != "BN":
                resolved[i] = override

    return levels, resolved


def _run_sequences(classes, levels, match, paragraph_level):
    """X10: yield (indices, sos, eos) for every isolating run sequence."""
    kept = [i for i, cls in enumerate(classes) if cls not in _REMOVED]
    runs = []
    for i in kept:
        if runs and levels[runs[-1][-1]] == levels[i]:
            runs[-1].append(i)
        else:
            runs.append([i])

    run_starting_at = {run[0]: run for run in runs}
    matched_pdis = set(match.values())
    position = {i: n for n, i in enumerate(kept)}

    for run in runs:
        if run[0] in matched_pdis:
            continue  # Continues the sequence of its isolate initiator.
        sequence = list(run)
        while classes[sequence[-1]] in _ISOLATES and sequence[-1] in match:
            sequence += run_starting_at[match[sequence[-1]]]

        level = levels[sequence[0]]
        before = position[sequence[0]] - 1
        after = position[sequence[-1]] + 1
        previous_level = levels[kept[before]] if before >= 0 else paragraph_level
        if after < len(kept) and classes[sequence[-1]] not in _ISOLATES:
            next_level = levels[kept[after]]
        else:
            next_level = paragraph_level
        sos = "R" if max(level, previous_level) % 2 else "L"
        eos = "R" if max(level, next_level) % 2 else "L"
        yield sequence, sos, eos


def _resolve_weak(cls, sos):
    """W1-W7, in place."""
    previous = sos
    for i, c in enumerate(cls):  # W1
        if c == "NSM":
            cls[i] = "ON" if previous in _ISOLATES or previous == "PDI" else previous
        previous = cls[i]

    strong = sos
    for i, c in enumerate(cls):  # W2
        if c in ("L", "R", "AL"):
            strong = c
        elif c == "EN" and strong == "AL":
            cls[i] = "AN"

    for i, c in enumerate(cls):  # W3
        if c == "AL":
            cls[i] = "R"

    for i in range(1, len(cls) - 1):  # W4
        if cls[i - 1] == cls[i + 1]:
            if cls[i] == "ES" and cls[i - 1] == "EN":
                cls[i] = "EN"
            elif cls[i] == "CS" and cls[i - 1] in ("EN", "AN"):
                cls[i] = cls[i - 1]

    i = 0
    while i < len(cls):  # W5
        if cls[i] == "ET":
            end = i
            while end < len(cls) and cls[end] == "ET":
                end += 1
            if (i > 0 and cls[i - 1] == "EN") or (end < len(cls) and cls[end] == "EN"):
                cls[i:end] = ["EN"] * (end - i)
            i = end
        else:
            i += 1

    strong = sos
    for i, c in enumerate(cls):
        if c in ("ES", "ET", "CS"):  # W6
            cls[i] = "ON"
        elif c in ("L", "R"):
            strong = c
        elif c == "EN" and strong == "L":  # W7
            cls[i] = "L"


def _strong_type(cls):
    if cls == "L":
        return "L"
    if cls in ("R", "EN", "AN"):
        return "R"
    return None


def _resolve_brackets(chars, original, cls, sos, embedding):
    """N0, in place."""
    pairs = []
    stack = []
    for i, char in enumerate(chars):
        if cls[i] != "ON":
            continue
        if char in _OPENING:
            if len(stack) == 63:
                # BD16: give up on the whole sequence.
                pairs = []
                break
            stack.append((_OPENING[char], i))
        elif char in _CLOSING:
            for depth in range(len(stack) - 1, -1, -1):
                if stack[depth][0] == char:
                    pairs.append((stack[depth][1], i))
                    del stack[depth:]
                    break

    for start, end in sorted(pairs):
        inside = {_strong_type(c) for c in cls[start + 1:end]} - {None}
        if embedding in inside:
            direction = embedding
        elif inside:
            context = sos
            for c in reversed(cls[:start]):
                if _strong_type(c):
                    context = _strong_type(c)
                    break
            direction = context if context != embedding else embedding
        else:
            continue
        for i in (start, end):
            cls[i] = direction
            # Marks that followed the bracket take its direction too.
            j = i + 1
            while j < len(cls) and original[j] == "NSM":
                cls[j] = direction
                j += 1


def _resolve_neutrals(cls, sos, eos, embedding):
    """N1-N2, in place."""
    i = 0
    while i < len(cls):
        if cls[i] not in _NEUTRAL:
            i += 1
            continue
        end = i
        while end < len(cls) and cls[end] in _NEUTRAL:
            end += 1
        before = _strong_type(cls[i - 1]) if i else sos
        after = _strong_type(cls[end]) if end < len(cls) else eos
        cls[i:end] = [before if before == after else embedding] * (end - i)
        i = end


def resolve_levels(text, paragraph_level):
    """Embedding level of every character; None for those X9 removes."""
    classes = [_bidi_class(c) for c in text]
    match = _match_isolates(classes)
    levels, resolved = _explicit_levels(classes, match, paragraph_level)

    sequences = list(_run_sequences(classes, levels, match, paragraph_level))
    for sequence, sos, eos in sequences:
        level = levels[sequence[0]]
        embedding = "R" if level % 2 else "L"
        original = [resolved[i] for i in sequence]
        cls = list(original)
        _resolve_weak(cls, sos)
        _resolve_brackets([text[i] for i in sequence], original, cls, sos, embedding)
        _resolve_neutrals(cls, sos, eos, embedding)
        for i, c in zip(sequence, cls):  # I1-I2
            if level % 2 == 0:
                levels[i] = level + {"L": 0, "R": 1, "AN": 2, "EN": 2}[c]
            else:
                levels[i] = level + (0 if c == "R" else 1)

    # L1: separators and trailing white space go back to the paragraph level.
    trailing = True
    for i in range(len(text) - 1, -1, -1):
        cls = classes[i]
        if cls in _REMOVED:
            continue
        if cls in ("B", "S"):
            levels[i] = paragraph_level
            trailing = True
        elif trailing and (cls == "WS" or cls in _ISOLATES or cls == "PDI"):
            levels[i] = paragraph_level
        else:
            trailing = False

    return [None if classes[i] in _REMOVED else level for i, level in enumerate(levels)]


def visual_order(levels):
    """L2: indices of `levels` in left-to-right display order."""
    order = list(range(len(levels)))
    if not levels:
        return order
    lowest_odd = min((level for level in levels if level % 2), default=None)
    if lowest_odd is None:
        return order
    for threshold in range(max(levels), lowest_odd - 1, -1):
        i = 0
        while i < len(order):
            if levels[order[i]] < threshold:
                i += 1
                continue
            end = i
            while end < len(order) and levels[order[end]] >= threshold:
                end += 1
            order[i:end] = reversed(order[i:end])
            i = end
    return order
