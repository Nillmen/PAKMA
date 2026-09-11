#!/usr/bin/env python3
"""
generate_pakma_prj.py - Generator for authentic PAKMA 2002 (.prj) Delphi project files.
Reverse-engineered from Borland Delphi 5.0 source code (paksave.pas, pakglob.pas, pakmain.pas).
"""

import math
import struct
import os

# --- Borland Delphi Real48 Floats ---

def float_to_real48(val: float) -> bytes:
    """Converts a Python float into Borland Delphi Real48 (6 bytes)."""
    if val == 0.0:
        return b'\x00' * 6
    sign = 1 if val < 0 else 0
    val = abs(val)
    k = math.floor(math.log2(val))
    f = (val / (2.0 ** k)) - 1.0
    mantissa = round(f * (2 ** 39))
    if mantissa >= (2 ** 39):
        k += 1
        mantissa = 0
    E = k + 129
    if not (0 < E <= 255):
        raise ValueError(f"Real48 overflow for value: {val}")
    b0 = E
    b1 = mantissa & 0xFF
    b2 = (mantissa >> 8) & 0xFF
    b3 = (mantissa >> 16) & 0xFF
    b4 = (mantissa >> 24) & 0xFF
    b5 = ((mantissa >> 32) & 0x7F) | (0x80 if sign else 0)
    return bytes([b0, b1, b2, b3, b4, b5])

def real48_to_float(b: bytes) -> float:
    """Decodes 6 bytes of Borland Delphi Real48 into Python float."""
    E = b[0]
    if E == 0:
        return 0.0
    sign = -1.0 if (b[5] & 0x80) else 1.0
    m = (b[5] & 0x7F)
    m = (m << 8) | b[4]
    m = (m << 8) | b[3]
    m = (m << 8) | b[2]
    m = (m << 8) | b[1]
    val = (1.0 + m / (2 ** 39)) * (2.0 ** (E - 129))
    return sign * val

# --- Pascal ShortString ---

def shortstring(text: str, max_len: int) -> bytes:
    """Encodes a string as Pascal ShortString (byte 0 = len, followed by chars, padded to max_len + 1)."""
    encoded = text.encode('latin1')[:max_len]
    pad_len = max_len - len(encoded)
    return bytes([len(encoded)]) + encoded + (b'\x00' * pad_len)

# --- Alignment and Stream Helpers ---

class PakmaStream:
    def __init__(self):
        self.buffer = bytearray()

    def tell(self) -> int:
        return len(self.buffer)

    def write_bytes(self, data: bytes):
        self.buffer.extend(data)

    def align4(self):
        """Aligns the stream to a 4-byte boundary (roundup(pos, 4))."""
        remainder = len(self.buffer) % 4
        if remainder != 0:
            self.buffer.extend(b'\x00' * (4 - remainder))

    def write_block(self, payload: bytes):
        """
        Emulates Delphi `speichere_block`:
        - Aligns to 4-byte boundary
        - Writes 4-byte payload size (Longint little-endian)
        - Writes payload bytes
        """
        self.align4()
        self.buffer.extend(struct.pack('<i', len(payload)))
        self.buffer.extend(payload)

    def write_attached_file(self, data: bytes):
        """
        Emulates Delphi `datei_anhaengen`:
        - Aligns to 4-byte boundary
        - Writes 4-byte file size (Longint little-endian)
        - Writes raw file data
        """
        self.align4()
        self.buffer.extend(struct.pack('<i', len(data)))
        if len(data) > 0:
            self.buffer.extend(data)

    def patch_int32(self, offset: int, value: int):
        self.buffer[offset:offset+4] = struct.pack('<i', value)

# --- Struct Builders ---

def make_ttrect(left: int, top: int, width: int, height: int, zoomed: bool = False) -> bytes:
    """TTRect record (17 bytes packed): left, top, Width, Height (Integer), zoomed (Boolean)."""
    return struct.pack('<iiii?', left, top, width, height, zoomed)

def make_projekt_daten(has_window: bool = False, bemerkungen_seek: int = 0) -> bytes:
    """
    Builds rprojekt_daten (893 bytes packed).
    Matches Sources/paksave.pas lines 125-160.
    """
    buf = bytearray()
    
    # x, y: Smallint (2 * 2 = 4 B)
    buf.extend(struct.pack('<hh', 50, 50))
    # breite, hoehe: Word (2 * 2 = 4 B)
    buf.extend(struct.pack('<HH', 1024, 768))
    # zoomed: Boolean (1 B)
    buf.extend(struct.pack('<?', False))
    # ausgabefenster_anzahl: Byte (1 B)
    buf.extend(struct.pack('<B', 1 if has_window else 0))
    # zwischenspeichern: Boolean (1 B)
    buf.extend(struct.pack('<?', True))

    # kern_compiliert: Byte (1 B) - 255 = id_nicht_compiliert
    buf.extend(struct.pack('<B', 255))
    # reproschieber: Smallint (2 B) - default 20
    buf.extend(struct.pack('<h', 20))
    # serielle_werte: array[1..4] of Longint (16 B)
    buf.extend(b'\x00' * 16)
    # build: Smallint (2 B) - 2
    buf.extend(struct.pack('<h', 2))
    # visedit: Boolean (1 B) - False
    buf.extend(struct.pack('<?', False))
    # was_zuerst_laden: twas_zuerst_laden (1 B) - 0 (cspakma)
    buf.extend(struct.pack('<B', 0))
    # ablauf: Byte (1 B) - 2 (id_start_repro)
    buf.extend(struct.pack('<B', 2))
    
    # editor_rect, startf_rect, rangef_rect: ttrect (3 * 17 = 51 B)
    buf.extend(make_ttrect(20, 10, 378, 310, False))
    buf.extend(make_ttrect(0, 120, 578, 200, False))
    buf.extend(make_ttrect(0, 100, 578, 200, False))
    
    # graphendatenimmerzeichnen: Boolean (1 B) - False
    buf.extend(struct.pack('<?', False))
    # serielle_werte_vorb: array[1..4] of array[2..8] of Longint (112 B)
    buf.extend(b'\x00' * 112)
    # editor_befehle, editor_normale_befehle, editor_mess_befehle, editor_variablen: Boolean (4 B)
    buf.extend(struct.pack('<????', False, True, False, True))
    # import_werte_spaltenanzahl: Longint (4 B) - 0
    buf.extend(struct.pack('<i', 0))

    # gitteranzeigen: Boolean (1 B) - False
    buf.extend(struct.pack('<?', False))
    # gitterfarbe: tcolor (4 B) - clSilver = $00C0C0C0
    buf.extend(struct.pack('<I', 0x00C0C0C0))
    # gitterposition: tgitterposition (1 B) - 1 (gpvorallenelementen)
    buf.extend(struct.pack('<B', 1))
    # gitterursprungx, gitterursprungy, gitterweite: Integer (12 B) - 0, 0, 10
    buf.extend(struct.pack('<iii', 0, 0, 10))
    # editorX_rect: ttrect (17 B)
    buf.extend(make_ttrect(20, 30, 378, 290, False))
    # graphendatenimmeraktualisieren: boolean (1 B) - True
    buf.extend(struct.pack('<?', True))
    # bemerkungen_seek: longint (4 B)
    buf.extend(struct.pack('<i', bemerkungen_seek))
    # editorX_ActivePage: Integer (4 B) - 0
    buf.extend(struct.pack('<i', 0))
    # SerielleMaus_Werte_Vorb: array[1..4] of array[1..8] of Longint (128 B)
    buf.extend(b'\x00' * 128)
    # GenaueExceptions: Boolean (1 B) - True
    buf.extend(struct.pack('<?', True))
    # Cassy_Werte_Vorb_u_meter: array[1..8] of array[1..8] of Longint (256 B)
    buf.extend(b'\x00' * 256)
    # Cassy_Werte_Vorb_zaehlen: array[1..8] of array[1..8] of Longint (256 B)
    buf.extend(b'\x00' * 256)
    # AutoCassySOK: Boolean (1 B) - False
    buf.extend(struct.pack('<?', False))

    assert len(buf) == 893, f"Expected rprojekt_daten size 893, got {len(buf)}"
    return bytes(buf)

def make_ausgabefenster_daten(title: str = "Ausgaben 1") -> bytes:
    """
    Builds rausgabefenster_daten (574 bytes packed).
    Matches Sources/paksave.pas lines 171-193.
    """
    buf = bytearray()
    
    # unterdaten_anzahl: Word (2 B) = EbenenGruppen (1) + Ebenen (1) = 2
    buf.extend(struct.pack('<H', 2))
    # titel: String[255] (256 B)
    buf.extend(shortstring(title, 255))
    # x, y: Smallint (4 B)
    buf.extend(struct.pack('<hh', 20, 20))
    # breite, hoehe: Word (4 B)
    buf.extend(struct.pack('<HH', 600, 420))
    # fenster_status: Longint (4 B) - 9 = SW_RESTORE
    buf.extend(struct.pack('<i', 9))
    # linienfarbe, fuellfarbe: TColor (8 B) - clBlack ($00000000), clWhite ($00FFFFFF)
    buf.extend(struct.pack('<II', 0x00000000, 0x00FFFFFF))

    # stempel_ein: Boolean (1 B)
    buf.extend(struct.pack('<?', False))
    # stempelschritt: Smallint (2 B)
    buf.extend(struct.pack('<h', 1))
    # element_anzahl: Word (2 B)
    buf.extend(struct.pack('<H', 0))
    # bild_datei: String[250] (251 B)
    buf.extend(shortstring("", 250))
    # bild_datum: Longint (4 B)
    buf.extend(struct.pack('<i', 0))
    # bild_id, bild_status, bild_typ: Byte (3 B)
    buf.extend(struct.pack('<BBB', 0, 0, 0))
    # bild_x, bild_y: Smallint (4 B)
    buf.extend(struct.pack('<hh', 0, 0))

    # bezug_graphx, bezug_graphy, bezug_index: Integer (12 B)
    buf.extend(struct.pack('<iii', -1, -1, -1))
    # bezug_punkt: TVerb_punkt (1 B) - 0 (startp)
    buf.extend(struct.pack('<B', 0))

    # EbenenGruppenAnzahl, GewaehlteEbenenGruppe: Integer (8 B)
    buf.extend(struct.pack('<ii', 1, 0))
    # EbenenAnzahl, AktiveEbene: Integer (8 B)
    buf.extend(struct.pack('<ii', 1, 0))

    assert len(buf) == 574, f"Expected rausgabefenster_daten size 574, got {len(buf)}"
    return bytes(buf)

def make_ebenen_gruppe(name: str = "Standard layer") -> bytes:
    """REbenenGruppe (512 bytes): Name String[255] (256 B) + Ebenen array[0..255] of Boolean (256 B)."""
    buf = bytearray()
    buf.extend(shortstring(name, 255))
    ebenen_flags = bytearray(256)
    ebenen_flags[0] = 1 # layer 0 active
    buf.extend(ebenen_flags)
    assert len(buf) == 512, f"Expected REbenenGruppe size 512, got {len(buf)}"
    return bytes(buf)

def make_ebene(name: str = "Standard group") -> bytes:
    """REbene (257 bytes): Name String[255] (256 B) + Sichtbar Boolean (1 B)."""
    buf = bytearray()
    buf.extend(shortstring(name, 255))
    buf.extend(struct.pack('<?', True)) # visible
    assert len(buf) == 257, f"Expected REbene size 257, got {len(buf)}"
    return bytes(buf)

# --- Project Generator ---

def build_pakma_project(
    output_path: str,
    has_window: bool = True,
    kern_code: str = "",
    editor_script: str = "",
    variables_text: str = "",
    notes_text: str = "Generated with Python PAKMA Project Builder for Borland Delphi 5/7."
):
    stream = PakmaStream()

    # 1. Header (38 bytes)
    # pakmaname: String[25] (26 B)
    stream.write_bytes(shortstring("Pakma-Projekt", 25))
    # version: Real48 (6 B) -> 4.94
    stream.write_bytes(float_to_real48(4.94))
    # dateigroesse: Longint (4 B) -> offset 32 (patch later)
    filesize_offset = stream.tell()
    stream.write_bytes(struct.pack('<i', 0))
    # unterdaten_anzahl: Word (2 B) -> 3
    stream.write_bytes(struct.pack('<H', 3))
    assert stream.tell() == 38, f"Header size is {stream.tell()}, expected 38"

    # 2. Block 1: rprojekt_daten
    # Offset in rprojekt_daten for bemerkungen_seek is offset 243
    # We will record the offset where rprojekt_daten payload starts to patch bemerkungen_seek
    rprojekt_daten_payload = make_projekt_daten(has_window=has_window, bemerkungen_seek=0)
    stream.align4() # pad from 38 to 40
    # Payload starts after the 4-byte block size
    rprojekt_daten_payload_offset = stream.tell() + 4
    stream.write_block(rprojekt_daten_payload)

    # 3. Editor files
    # 3a. tempX.tmp (Kern)
    stream.write_attached_file(kern_code.encode('latin1') if kern_code else b'')
    # 3b. editor_wrkfile
    default_editor = "{P   1}{Editor-Einstellungen=I1K1S1A1F1}\r\n" + editor_script
    stream.write_attached_file(default_editor.encode('latin1'))
    # 3c. var_datfile
    stream.write_attached_file(variables_text.encode('latin1') if variables_text else b'')

    # 4. Range files
    default_range = "Standard\r\nAlternative 1\r\nAlternative 2\r\n1\r\n"
    stream.write_attached_file(default_range.encode('latin1')) # range_datfile
    stream.write_attached_file(b"Standard\r\n") # range_wrkfile

    # 5. Graph file
    stream.write_attached_file(b'') # graphdat_file (empty)

    # 6. Messdaten file
    stream.write_attached_file(b'') # mesfile (empty)

    # 7. Windows (speichere_daten_alle_ausgabefenster)
    if has_window:
        # rausgabefenster_daten block
        stream.write_block(make_ausgabefenster_daten("Ausgaben 1"))
        # REbenenGruppe block
        stream.write_block(make_ebenen_gruppe("Standard layer"))
        # REbene block
        stream.write_block(make_ebene("Standard group"))
        # 0 elements

    # 8. Trailing appended files
    # 8a. kern.pas
    stream.write_attached_file(b'')
    # 8b. Bemerkungen.txt (record offset)
    stream.align4()
    bemerkungen_seek_pos = stream.tell()
    stream.write_attached_file(notes_text.encode('latin1') if notes_text else b'')
    # 8c. Vorschau_.tmp (compressed preview thumbnail, 0 bytes if none)
    stream.write_attached_file(b'')

    # Final patches:
    total_size = stream.tell()
    stream.patch_int32(filesize_offset, total_size)
    # Patch bemerkungen_seek inside rprojekt_daten (offset 243 inside payload)
    stream.patch_int32(rprojekt_daten_payload_offset + 243, bemerkungen_seek_pos)

    # Save to disk
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, 'wb') as f:
        f.write(stream.buffer)

    print(f"Generated PAKMA project: {output_path} ({total_size} bytes)")
    return total_size

if __name__ == '__main__':
    base_dir = r"d:\tam\stu\reverse\PAKMA"
    delphi_dir = os.path.join(base_dir, "PAKMA_BorlandDelphi5.0")
    
    # 1. Minimal project (0 windows)
    p1 = os.path.join(delphi_dir, "minimal_demo.prj")
    build_pakma_project(p1, has_window=False, notes_text="PAKMA 2002 Minimal Project - Generated from Python")

    # 2. Window demo (1 window ready for drawing)
    p2 = os.path.join(delphi_dir, "window_demo.prj")
    build_pakma_project(p2, has_window=True, notes_text="PAKMA 2002 Project with Output Window - Generated from Python")

    # 3. Harmonic Oscillator (Kern simulation model)
    kern_harmonic = """//
// PAKMA Harmonic Oscillator Kern
//
v := v - (D / m) * y * dt;
y := y + v * dt;
t := t + dt;
"""
    editor_harmonic = """dt = 0.01;
m = 1.0;
D = 10.0;
y = 10.0;
v = 0.0;
t = 0.0;
"""
    p3 = os.path.join(delphi_dir, "harmonic_oscillator.prj")
    build_pakma_project(
        p3,
        has_window=True,
        kern_code=kern_harmonic,
        editor_script=editor_harmonic,
        notes_text="Harmonic Oscillator Model (m=1.0, D=10.0, y0=10.0) generated from Python."
    )
