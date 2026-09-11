#!/usr/bin/env python3
"""
verify_pakma_prj.py - Emulates Delphi PAKMA lade_projekt to rigorously validate .prj files.
"""

import os
import struct
from generate_pakma_prj import real48_to_float

def verify_pakma_prj(filepath: str):
    print(f"\n==================================================")
    print(f"Verifying PAKMA Project: {os.path.basename(filepath)}")
    print(f"==================================================")

    file_bytes = open(filepath, 'rb').read()
    filesize = len(file_bytes)
    pos = 0

    def align4():
        nonlocal pos
        rem = pos % 4
        if rem != 0:
            pos += (4 - rem)

    def read_block(expected_size=None) -> bytes:
        nonlocal pos
        align4()
        if pos + 4 > filesize:
            raise ValueError(f"Unexpected EOF while reading block size at offset {pos}")
        block_size, = struct.unpack('<i', file_bytes[pos:pos+4])
        pos += 4
        if expected_size is not None and block_size != expected_size:
            raise ValueError(f"Block size mismatch at offset {pos-4}: expected {expected_size}, got {block_size}")
        if pos + block_size > filesize:
            raise ValueError(f"Unexpected EOF while reading payload of {block_size} bytes at offset {pos}")
        payload = file_bytes[pos:pos+block_size]
        pos += block_size
        return payload

    def read_attached_file(name="Attached file") -> bytes:
        nonlocal pos
        align4()
        if pos + 4 > filesize:
            raise ValueError(f"Unexpected EOF while reading attached file size for {name} at offset {pos}")
        fsize, = struct.unpack('<i', file_bytes[pos:pos+4])
        pos += 4
        if pos + fsize > filesize:
            raise ValueError(f"Unexpected EOF while reading {name} data of {fsize} bytes at offset {pos}")
        data = file_bytes[pos:pos+fsize]
        pos += fsize
        return data

    # 1. Header (38 bytes)
    if filesize < 38:
        raise ValueError(f"File too short ({filesize} < 38)")
    
    header = file_bytes[:38]
    pos = 38

    name_len = header[0]
    pakmaname = header[1:1+name_len].decode('latin1', errors='ignore')
    version_bytes = header[26:32]
    version = real48_to_float(version_bytes)
    reported_filesize, = struct.unpack('<i', header[32:36])
    unterdaten_anzahl, = struct.unpack('<H', header[36:38])

    print(f"[Header] PakmaName: '{pakmaname}' (len={name_len})")
    print(f"[Header] Version: {version:.2f}")
    print(f"[Header] Dateigroesse: {reported_filesize} (Actual: {filesize})")
    print(f"[Header] Unterdaten-Anzahl: {unterdaten_anzahl}")

    # Check 1: File size
    if reported_filesize != filesize:
        raise AssertionError(f"Check Dateigroesse failed: header reported {reported_filesize} != actual {filesize}")
    print("  -> Dateigroesse check PASSED")

    # Check 2: Header string
    if pakmaname != "Pakma-Projekt":
        raise AssertionError(f"Check Dateityp failed: expected 'Pakma-Projekt', got '{pakmaname}'")
    print("  -> Dateityp check PASSED")

    # Check 3: Version
    if round(version, 2) != 4.94:
        raise AssertionError(f"Check Version failed: expected 4.94, got {version}")
    print("  -> Version check PASSED (4.94 matches pakma_version)")

    # 2. Block 1: rprojekt_daten (893 bytes)
    pdaten = read_block(expected_size=893)
    x, y, w, h = struct.unpack('<hhHH', pdaten[0:8])
    zoomed = bool(pdaten[8])
    ausgabefenster_anzahl = pdaten[9]
    zwischenspeichern = bool(pdaten[10])
    kern_compiliert = pdaten[11]
    reproschieber, = struct.unpack('<h', pdaten[12:14])
    build, = struct.unpack('<h', pdaten[30:32])
    bemerkungen_seek, = struct.unpack('<i', pdaten[243:247])

    print(f"[rprojekt_daten] Bounds: ({x}, {y}, {w}x{h}), Zoomed={zoomed}")
    print(f"[rprojekt_daten] Windows Count: {ausgabefenster_anzahl}, Build: {build}")
    print(f"[rprojekt_daten] Reproschieber: {reproschieber}, KernCompiliert: {kern_compiliert}")
    print(f"[rprojekt_daten] Bemerkungen Seek: {bemerkungen_seek}")
    print("  -> rprojekt_daten parsed successfully (893 bytes)")

    # 3. Editor files
    kern_data = read_attached_file("tempX.tmp (Kern)")
    editor_data = read_attached_file("editor_wrkfile (temp.pwk)")
    var_data = read_attached_file("var_datfile (var.dat)")
    print(f"[Editor Files] Kern={len(kern_data)} B, EditorWrk={len(editor_data)} B, VarDat={len(var_data)} B")

    # 4. Range files
    range_dat = read_attached_file("range_datfile (temp.dat)")
    range_wrk = read_attached_file("range_wrkfile (temp.dwk)")
    print(f"[Range Files] RangeDat={len(range_dat)} B, RangeWrk={len(range_wrk)} B")

    # 5. Graph file
    graph_dat = read_attached_file("graphdat_file (graf.dat)")
    print(f"[Graph File] GraphDat={len(graph_dat)} B")

    # 6. Messdaten file
    mes_data = read_attached_file("mesfile (MESTMP)")
    print(f"[Messdaten File] MesFile={len(mes_data)} B")

    # 7. Output Windows
    if ausgabefenster_anzahl > 0:
        for win_idx in range(ausgabefenster_anzahl):
            win_payload = read_block(expected_size=574)
            win_title_len = win_payload[2]
            win_title = win_payload[3:3+win_title_len].decode('latin1')
            wx, wy = struct.unpack('<hh', win_payload[258:262])
            ww, wh = struct.unpack('<HH', win_payload[262:266])
            wstatus, = struct.unpack('<i', win_payload[266:270])
            grp_count, = struct.unpack('<i', win_payload[558:562])
            layer_count, = struct.unpack('<i', win_payload[566:570])
            print(f"  [Window {win_idx+1}] Title: '{win_title}', Size: ({wx}, {wy}, {ww}x{wh})")
            print(f"  [Window {win_idx+1}] Layer Groups: {grp_count}, Layers: {layer_count}")
            
            # Layer group blocks
            for g in range(grp_count):
                grp_block = read_block(expected_size=512)
                gname_len = grp_block[0]
                gname = grp_block[1:1+gname_len].decode('latin1')
                print(f"    -> Layer Group {g+1}: '{gname}' (512 B)")

            # Layer blocks
            for l in range(layer_count):
                layer_block = read_block(expected_size=257)
                lname_len = layer_block[0]
                lname = layer_block[1:1+lname_len].decode('latin1')
                print(f"    -> Layer {l+1}: '{lname}' (257 B)")

    # 8. Trailing appended files
    kern_pas = read_attached_file("kern.pas")
    print(f"[Trailing] kern.pas: {len(kern_pas)} B")
    
    align4()
    actual_bemerkungen_seek = pos
    bemerkungen = read_attached_file("Bemerkungen.txt")
    print(f"[Trailing] Bemerkungen.txt: {len(bemerkungen)} B (at offset {actual_bemerkungen_seek})")
    if bemerkungen_seek != actual_bemerkungen_seek:
        raise AssertionError(f"Bemerkungen seek mismatch: header says {bemerkungen_seek}, actual is {actual_bemerkungen_seek}")
    print(f"  -> bemerkungen_seek exact match ({bemerkungen_seek})")

    vorschau = read_attached_file("Vorschau_.tmp")
    print(f"[Trailing] Vorschau_.tmp: {len(vorschau)} B")

    align4()
    if pos != filesize:
        raise AssertionError(f"Stream position ({pos}) does not match exact file size ({filesize})! Extra bytes remaining: {filesize - pos}")

    print(f"\nSUCCESS: '{os.path.basename(filepath)}' is 100% VALID and compliant with PAKMA 2002 Delphi 5/7 specifications!\n")

if __name__ == '__main__':
    base_dir = r"d:\tam\stu\reverse\PAKMA\PAKMA_BorlandDelphi5.0"
    for filename in ["minimal_demo.prj", "window_demo.prj", "harmonic_oscillator.prj"]:
        path = os.path.join(base_dir, filename)
        verify_pakma_prj(path)
