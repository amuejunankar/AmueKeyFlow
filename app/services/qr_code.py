"""A small QR Code encoder, just enough for Wi-Fi sharing payloads.

No third-party package is available to this project, so this module implements
the parts of ISO/IEC 18004 a ``WIFI:`` payload needs: byte mode, versions 1-10,
error correction level M and automatic mask selection.  It returns a matrix of
booleans; drawing it is the UI's job.
"""

from __future__ import annotations

#: version -> (total codewords, EC codewords per block, [(blocks, data codewords)])
_BLOCKS_M: dict[int, tuple[int, int, list[tuple[int, int]]]] = {
    1: (26, 10, [(1, 16)]),
    2: (44, 16, [(1, 28)]),
    3: (70, 26, [(1, 44)]),
    4: (100, 18, [(2, 32)]),
    5: (134, 24, [(2, 43)]),
    6: (172, 16, [(4, 27)]),
    7: (196, 18, [(4, 31)]),
    8: (242, 22, [(2, 38), (2, 39)]),
    9: (292, 22, [(3, 36), (2, 37)]),
    10: (346, 26, [(4, 43), (1, 44)]),
}

_ALIGN: dict[int, tuple[int, ...]] = {
    1: (),
    2: (6, 18),
    3: (6, 22),
    4: (6, 26),
    5: (6, 30),
    6: (6, 34),
    7: (6, 22, 38),
    8: (6, 24, 42),
    9: (6, 26, 46),
    10: (6, 28, 50),
}

#: Error correction level M is two bits ``00`` in the format word.
_FORMAT_ECC_M = 0b00
_FORMAT_MASK = 0x5412
_FORMAT_GEN = 0x537
_VERSION_GEN = 0x1F25


# -- GF(256) and Reed-Solomon ----------------------------------------------
_EXP = [0] * 512
_LOG = [0] * 256
_value = 1
for _index in range(255):
    _EXP[_index] = _value
    _LOG[_value] = _index
    _value <<= 1
    if _value & 0x100:
        _value ^= 0x11D
for _index in range(255, 512):
    _EXP[_index] = _EXP[_index - 255]


def _mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _EXP[_LOG[a] + _LOG[b]]


_GENERATORS: dict[int, list[int]] = {}


def _generator(degree: int) -> list[int]:
    """Reed-Solomon generator polynomial of the requested degree."""
    cached = _GENERATORS.get(degree)
    if cached is not None:
        return cached
    poly = [1]
    for i in range(degree):
        result = [0] * (len(poly) + 1)
        for j, coefficient in enumerate(poly):
            result[j] ^= coefficient
            result[j + 1] ^= _mul(coefficient, _EXP[i])
        poly = result
    _GENERATORS[degree] = poly
    return poly


def reed_solomon(data: list[int], degree: int) -> list[int]:
    """EC codewords for one block of data codewords."""
    generator = _generator(degree)
    remainder = [0] * degree
    for byte in data:
        factor = byte ^ remainder[0]
        remainder = remainder[1:] + [0]
        for i in range(degree):
            remainder[i] ^= _mul(generator[i + 1], factor)
    return remainder


def _data_blocks(version: int) -> list[int]:
    total, ec, groups = _BLOCKS_M[version]
    return [size for count, size in groups for _ in range(count)]


def _data_capacity(version: int) -> int:
    return sum(_data_blocks(version))


def _version_for(length: int) -> int:
    for version in sorted(_BLOCKS_M):
        count_bits = 8 if version < 10 else 16
        if 4 + count_bits + 8 * length <= _data_capacity(version) * 8:
            return version
    raise ValueError("payload is too long for a version 1-10 QR code")


def _push(bits: list[int], value: int, length: int) -> None:
    for shift in range(length - 1, -1, -1):
        bits.append((value >> shift) & 1)


def _data_codewords(payload: bytes, version: int) -> list[int]:
    capacity = _data_capacity(version)
    count_bits = 8 if version < 10 else 16
    bits: list[int] = []
    _push(bits, 0b0100, 4)  # byte mode
    _push(bits, len(payload), count_bits)
    for byte in payload:
        _push(bits, byte, 8)

    limit = capacity * 8
    _push(bits, 0, min(4, limit - len(bits)))
    while len(bits) % 8:
        bits.append(0)
    codewords = [
        int("".join(str(bit) for bit in bits[i : i + 8]), 2) for i in range(0, len(bits), 8)
    ]
    pads = (0xEC, 0x11)
    index = 0
    while len(codewords) < capacity:
        codewords.append(pads[index % 2])
        index += 1
    return codewords


def _interleave(codewords: list[int], version: int) -> list[int]:
    _, ec_count, groups = _BLOCKS_M[version]
    blocks: list[list[int]] = []
    offset = 0
    for count, size in groups:
        for _ in range(count):
            blocks.append(codewords[offset : offset + size])
            offset += size
    ec_blocks = [reed_solomon(block, ec_count) for block in blocks]

    out: list[int] = []
    longest = max(len(block) for block in blocks)
    for i in range(longest):
        for block in blocks:
            if i < len(block):
                out.append(block[i])
    for i in range(ec_count):
        for ec_block in ec_blocks:
            out.append(ec_block[i])
    return out


# -- matrix construction ----------------------------------------------------
def _base_matrix(version: int) -> tuple[list[list[bool]], list[list[bool]]]:
    size = 17 + version * 4
    matrix = [[False] * size for _ in range(size)]
    reserved = [[False] * size for _ in range(size)]

    def put(row: int, col: int, value: bool) -> None:
        matrix[row][col] = value
        reserved[row][col] = True

    # Finder patterns with their separators.
    for row0, col0 in ((0, 0), (0, size - 7), (size - 7, 0)):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                row, col = row0 + dr, col0 + dc
                if not (0 <= row < size and 0 <= col < size):
                    continue
                inside = 0 <= dr <= 6 and 0 <= dc <= 6
                if not inside:
                    put(row, col, False)
                    continue
                edge = dr in (0, 6) or dc in (0, 6)
                core = 2 <= dr <= 4 and 2 <= dc <= 4
                put(row, col, edge or core)

    # Timing patterns.
    for i in range(8, size - 8):
        put(6, i, i % 2 == 0)
        put(i, 6, i % 2 == 0)

    # Alignment patterns.
    centers = _ALIGN[version]
    for row in centers:
        for col in centers:
            if (row, col) in ((6, 6), (6, size - 7), (size - 7, 6)):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    put(row + dr, col + dc, max(abs(dr), abs(dc)) != 1)

    # Dark module.
    matrix[size - 8][8] = True
    reserved[size - 8][8] = True

    # Reserve the format information areas (written per mask later).
    for i in range(9):
        reserved[8][i] = True
        reserved[i][8] = True
    for i in range(8):
        reserved[8][size - 1 - i] = True
        reserved[size - 1 - i][8] = True

    # Version information for versions 7 and up.
    if version >= 7:
        bits = _version_bits(version)
        for i in range(18):
            bit = bool((bits >> i) & 1)
            put(i // 3, i % 3 + size - 11, bit)
            put(i % 3 + size - 11, i // 3, bit)

    return matrix, reserved


def _version_bits(version: int) -> int:
    remainder = version
    for _ in range(12):
        remainder = (remainder << 1) ^ ((remainder >> 11) * _VERSION_GEN)
    return (version << 12) | remainder


def _format_bits(mask: int) -> int:
    data = (_FORMAT_ECC_M << 3) | mask
    remainder = data
    for _ in range(10):
        remainder = (remainder << 1) ^ ((remainder >> 9) * _FORMAT_GEN)
    return ((data << 10) | remainder) ^ _FORMAT_MASK


def _place_format(matrix: list[list[bool]], mask: int) -> None:
    bits = _format_bits(mask)
    size = len(matrix)

    def bit(index: int) -> bool:
        return bool((bits >> index) & 1)

    for i in range(6):
        matrix[8][i] = bit(i)
    matrix[8][7] = bit(6)
    matrix[8][8] = bit(7)
    matrix[7][8] = bit(8)
    for i in range(9, 15):
        matrix[14 - i][8] = bit(i)

    for i in range(7):
        matrix[size - 1 - i][8] = bit(i)
    matrix[8][size - 8] = bit(7)
    for i in range(8, 15):
        matrix[8][size - 15 + i] = bit(i)

    matrix[size - 8][8] = True  # dark module


def _place_data(
    matrix: list[list[bool]], reserved: list[list[bool]], codewords: list[int]
) -> None:
    size = len(matrix)
    bits: list[int] = []
    for codeword in codewords:
        for shift in range(7, -1, -1):
            bits.append((codeword >> shift) & 1)

    index = 0
    upward = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
            continue
        rows = range(size - 1, -1, -1) if upward else range(size)
        for row in rows:
            for current in (col, col - 1):
                if reserved[row][current]:
                    continue
                bit = bits[index] if index < len(bits) else 0
                matrix[row][current] = bool(bit)
                index += 1
        upward = not upward
        col -= 2


_MASKS = (
    lambda row, col: (row + col) % 2 == 0,
    lambda row, col: row % 2 == 0,
    lambda row, col: col % 3 == 0,
    lambda row, col: (row + col) % 3 == 0,
    lambda row, col: (row // 2 + col // 3) % 2 == 0,
    lambda row, col: (row * col) % 2 + (row * col) % 3 == 0,
    lambda row, col: ((row * col) % 2 + (row * col) % 3) % 2 == 0,
    lambda row, col: ((row + col) % 2 + (row * col) % 3) % 2 == 0,
)


def _apply_mask(matrix: list[list[bool]], reserved: list[list[bool]], mask: int) -> None:
    condition = _MASKS[mask]
    for row in range(len(matrix)):
        for col in range(len(matrix)):
            if not reserved[row][col] and condition(row, col):
                matrix[row][col] = not matrix[row][col]


def _penalty(matrix: list[list[bool]]) -> int:
    size = len(matrix)
    score = 0

    lines = [list(row) for row in matrix]
    lines += [[matrix[row][col] for row in range(size)] for col in range(size)]
    for line in lines:
        run = 1
        for i in range(1, size):
            if line[i] == line[i - 1]:
                run += 1
            else:
                if run >= 5:
                    score += 3 + (run - 5)
                run = 1
        if run >= 5:
            score += 3 + (run - 5)

    for row in range(size - 1):
        for col in range(size - 1):
            if (
                matrix[row][col]
                == matrix[row][col + 1]
                == matrix[row + 1][col]
                == matrix[row + 1][col + 1]
            ):
                score += 3

    pattern_a = [True, False, True, True, True, False, True, False, False, False, False]
    pattern_b = pattern_a[::-1]
    for line in lines:
        for i in range(size - 10):
            window = line[i : i + 11]
            if window == pattern_a or window == pattern_b:
                score += 40

    dark = sum(1 for row in matrix for cell in row if cell)
    percent = dark * 100 // (size * size)
    score += 10 * (abs(percent - 50) // 5)
    return score


def encode(text: str) -> list[list[bool]]:
    """A QR matrix (True is a dark module) for ``text`` at error level M."""
    payload = text.encode("utf-8")
    version = _version_for(len(payload))
    codewords = _data_codewords(payload, version)
    interleaved = _interleave(codewords, version)
    base, reserved = _base_matrix(version)
    _place_data(base, reserved, interleaved)

    best: tuple[int, list[list[bool]]] | None = None
    for mask in range(8):
        candidate = [row[:] for row in base]
        _apply_mask(candidate, reserved, mask)
        _place_format(candidate, mask)
        score = _penalty(candidate)
        if best is None or score < best[0]:
            best = (score, candidate)
    return best[1]


def module_size(matrix: list[list[bool]], quiet_zone: int = 4) -> int:
    return len(matrix) + quiet_zone * 2
