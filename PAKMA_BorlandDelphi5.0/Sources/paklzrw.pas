unit paklzrw;

{$r-}
{$q-}

interface

const 
  BufferMaxSize = 32768;
  BufferMax = BufferMaxSize - 1;
  FLAG_Copied = $80;
  FLAG_Compress = $40;
  CompIdentifier: LONGINT = (((((((Ord('O') shl 8) + Ord('L')) shl 8) + Ord('I')) shl 8) + Ord('G')) shl 8);

  Komprimierungsfehler: array[0..5] of String[60] = ('KEIN FEHLER - ALLES OK',
    'QUELLDATEI NICHT GEFUNDEN',
    'FEHLER BEIM ÖFFNEN DER QUELLDATEI',
    'FEHLER BEIM SCHREIBEN AUF ZIELDATEI',
    'FEHLER 1 BEIM SCHREIBEN DER BLÖCKE DER ZIELDATEI',
    'FEHLER 2 BEIM SCHREIBEN DER BLÖCKE DER ZIELDATEI');

  EntKomprimierungsfehler: array[0..7] of String[60] = ('KEIN FEHLER - ALLES OK.',
    'QUELLDATEI NICHT GEFUNDEN',
    'FEHLER BEIM ÖFFNEN DER QUELLDATEI',
    'FEHLER BEIM LESEN VON QUELLDATEI',
    'QUELLDATEI IST NICHT KOMPRIMIERT',
    'FEHLER 1 BEIM LESEN DER BLÖCKE DER QUELLDATEI',
    'FEHLER 2 BEIM LESEN DER BLÖCKE DER QUELLDATEI',
    'FEHLER BEIM SCHREIBEN DER BLÖCKE DER ZIELDATEI');


type 
  BufferIndex = 0..BufferMax;
  BufferSize = 0..BufferMaxSize;
  BufferArray = array[BufferIndex] of BYTE;
  BufferPtr = ^BufferArray;
  pbuffer = ^dbuffer;
  dbuffer = array[0..16390] of BYTE;

var 
  SRCFP, DSTFP: file;
  SRCBuf, DSTBuf: pbuffer;
  SRCSize, DSTSize: Smallint;
  Tmp, Tmp2: Integer;
  Identifier: LONGINT;
  InSize, OutSize: LONGINT;

function Compression(Source, Dest: BufferPtr;
  SourceSize: BufferSize): BufferSize;

function Decompression(Source, Dest: BufferPtr;
  SourceSize: BufferSize): BufferSize;

function LZRWKomprimiere(Quelle, Ziel: shortstring): Smallint;
{ Komprimierungsfehler:
0: KEIN FEHLER - ALLES OK.
1: QUELLDATEI NICHT GEFUNDEN
2: FEHLER BEIM ÖFFNEN DER QUELLDATEI
3: FEHLER BEIM SCHREIBEN AUF ZIELDATEI
4: FEHLER 1 BEIM SCHREIBEN DER BLÖCKE DER ZIELDATEI
5: FEHLER 2 BEIM SCHREIBEN DER BLÖCKE DER ZIELDATEI
}


function LZRWEntkomprimiere(Quelle, Ziel: shortstring): Smallint;
{ Entkomprimierungsfehler:
0: KEIN FEHLER - ALLES OK.
1: QUELLDATEI NICHT GEFUNDEN
2: FEHLER BEIM ÖFFNEN DER QUELLDATEI
3: FEHLER BEIM LESEN VON QUELLDATEI
4: QUELLDATEI IST NICHT KOMPRIMIERT
5: FEHLER 1 BEIM LESEN DER BLÖCKE DER QUELLDATEI
6: FEHLER 2 BEIM LESEN DER BLÖCKE DER QUELLDATEI
7: FEHLER BEIM SCHREIBEN DER BLÖCKE DER ZIELDATEI
}






implementation

uses pakglob;

type 
  HashTable = array[0..4095] of Smallint;

function GetMatch(Source: BufferPtr;
  X: BufferIndex;
  SourceSize: BufferSize;
  var Hash: HashTable;
  var Size: WORD;
  var Pos: BufferIndex): BOOLEAN;
var 
  HashValue: WORD;
begin
  HashValue := (40543 * ((((Source^[X] shl 4) xor Source^[X + 1]) shl 4) xor
    Source^[X + 2]) shr 4) and $0FFF;
  GetMatch := False;
  if (Hash[HashValue] <> -1) and (X - Hash[HashValue] < 4096) then
  begin
    Pos := Hash[HashValue];
    Size := 0;
    while ((Size < 18) and (Source^[X + Size] = Source^[Pos + Size]) and (X + Size < SourceSize)) do INC(Size);
    GetMatch := (Size >= 3)
  end;
  Hash[HashValue] := X
end;


function Compression(Source, Dest: BufferPtr;
  SourceSize: BufferSize): BufferSize;
var 
  Hash: HashTable;
  Key, Bit, Command, Size: WORD;
  X, Y, Z, Pos: BufferIndex;
begin
  for Key := 0 to 4095 do Hash[Key] := -1;
  Dest^[0] := FLAG_Compress;
  X := 0;
  Y := 3;
  Z := 1;
  Bit := 0;
  Command := 0;
  while (X < SourceSize) and (Y <= SourceSize) do
  begin
    if (Bit > 15) then
    begin
      Dest^[Z] := HI(Command);
      Dest^[Z + 1] := LO(Command);
      Z := Y;
      Bit := 0;
      INC(Y, 2)
    end;
    Size := 1;
    while ((Source^[X] = Source^[X + Size]) and (Size < $FFF) and (X + Size < SourceSize)) do INC(Size);
    if (Size >= 16) then 
    begin
      Dest^[Y] := 0;
      Dest^[Y + 1] := HI(Size - 16);
      Dest^[Y + 2] := LO(Size - 16);
      Dest^[Y + 3] := Source^[X];
      INC(Y, 4);
      INC(X, Size);
      Command := Word(Command shl 1) + 1
    end
    else if (GetMatch(Source, X, SourceSize, Hash, Size, Pos)) then 
    begin
      Key := ((X - Pos) shl 4) + (Size - 3);
      Dest^[Y] := HI(Key);
      Dest^[Y + 1] := LO(Key);
      INC(Y, 2);
      INC(X, Size);
      Command := Word(Command shl 1) + 1
    end
    else 
    begin
      Dest^[Y] := Source^[X];
      INC(Y);
      INC(X);
      Command := Word(Command shl 1)
    end;
    INC(Bit);
  end;
  Command := Word(Command shl (16 - Bit));
  Dest^[Z] := HI(Command);
  Dest^[Z + 1] := LO(Command);
  if (Y > SourceSize) then
  begin
    MOVE(Source^[0], Dest^[1], SourceSize);
    Dest^[0] := FLAG_Copied;
    Y := SUCC(SourceSize)
  end;
  Compression := Y
end;

function Decompression(Source, Dest: BufferPtr;
  SourceSize: BufferSize): BufferSize;
var 
  X, Y, Pos: BufferIndex;
  Command, Size, K: WORD;
  Bit: BYTE;
begin
  if (Source^[0] = FLAG_Copied) then for Y := 1 to PRED(SourceSize) do Dest^[PRED(Y)] := Source^[Y]
  else 
  begin
    Y := 0;
    X := 3;
    Command := (Source^[1] shl 8) + Source^[2];
    Bit := 16;
    while (X < SourceSize) do
    begin
      if (Bit = 0) then
      begin
        Command := (Source^[X] shl 8) + Source^[X + 1];
        Bit := 16;
        INC(X, 2)
      end;
      if ((Command and $8000) = 0) then 
      begin
        Dest^[Y] := Source^[X];
        INC(X);
        INC(Y)
      end
      else 
      begin
        Pos := ((Source^[X] shl 4) + (Source^[X + 1] shr 4));
        if (Pos = 0) then 
        begin
          {----------------------------------------------------------------}
          Size := (Source^[X + 1] shl 8) + Source^[X + 2] + 15;
          for K := 0 to Size do Dest^[Y + K] := Source^[X + 3];
          INC(X, 4);
          INC(Y, Size + 1)
          {----------------------------------------------------------------}
        end
        else 
        begin
          {----------------------------------------------------------------}
          Size := (Source^[X + 1] and $0F) + 2;
          for K := 0 to Size do Dest^[Y + K] := Dest^[Y - Pos + K];
          INC(X, 2);
          INC(Y, Size + 1)
          {----------------------------------------------------------------}
        end;
      end;
      Command := Word(Command shl 1);
      DEC(Bit)
    end
  end;
  Decompression := Y
end;


function LZRWKomprimiere(Quelle, Ziel: shortstring): Smallint;
var 
  WERT: Smallint;
begin
  WERT := 0;
  assignfile(SRCFP, QUELLE);
  assignfile(DSTFP, ZIEL);
  RESET(SRCFP, 1);
  if (IOResult <> 0) then
  begin
    WERT := 1;
  end;
  if WERT <> 0 then LZRWkomprimiere := WERT;
  if WERT <> 0 then EXIT;

  REWRITE(DSTFP, 1);
  if (IOResult <> 0) then
  begin
    closefile(SRCFP);
    WERT := 2;
  end;
  if WERT <> 0 then LZRWkomprimiere := WERT;
  if WERT <> 0 then EXIT;

  BLOCKWRITE(DSTFP, CompIdentifier, sizeof(Longint), Tmp);
  if (Tmp <> SIZEOF(LONGINT)) then
  begin
    closefile(SRCFP);
    closefile(DSTFP);

    datei_loeschen(ziel);{&SB117: geändert}
  end;
  if WERT <> 0 then LZRWkomprimiere := WERT;
  if WERT <> 0 then EXIT;
  SRCSize := 16384;
  InSize := 0;
  OutSize := SIZEOF(LONGINT);
  srcbuf := new(pbuffer);
  dstbuf := new(pbuffer);
  while (SRCSize = 16384) do
    begin
      BLOCKREAD(SRCFP, SRCBuf^[0], 16384,Tmp2);
    SRCSize := Tmp2;
    INC(InSize, SRCSize);
    DSTSize := Compression(ADDR(SRCBuf^[0]),
      ADDR(DSTBuf^[0]), SRCSize);
    BLOCKWRITE(DSTFP, DSTSize, SIZEOF(WORD), Tmp);
    INC(OutSize, Tmp);
    if (Tmp <> SIZEOF(WORD)) then
    begin
      closefile(SRCFP);
      closefile(DSTFP);

      datei_loeschen(ziel);{&SB117: geändert}

      WERT := 4;
    end;
    if WERT <> 0 then LZRWkomprimiere := WERT;
    if WERT <> 0 then EXIT;
    BLOCKWRITE(DSTFP, DSTBuf^[0], DSTSize, Tmp);
    INC(OutSize, Tmp);
    if (Tmp <> DSTSize) then
    begin
      closefile(SRCFP);
      closefile(DSTFP);

      datei_loeschen(ziel);{&SB117: geändert}

      WERT := 5;
    end;
    if WERT <> 0 then LZRWkomprimiere := WERT;
    if WERT <> 0 then EXIT;
  end;
  dispose(srcbuf);
  dispose(dstbuf);
  if WERT = 0 then
  begin
    closefile(SRCFP);
    closefile(DSTFP);
  end;
  LZRWkomprimiere := WERT;
end;



function LZRWEntkomprimiere(Quelle, Ziel: shortstring): Smallint;
var 
  WERT: Smallint;
begin
  WERT := 0;
  assignfile(SRCFP, Quelle);
  assignfile(DSTFP, ZIEL);
  RESET(SRCFP, 1);
  if (IOResult <> 0) then
  begin
    WERT := 1;
  end;
  if WERT <> 0 then LZRWentkomprimiere := WERT;
  if WERT <> 0 then EXIT;
  REWRITE(DSTFP, 1);
  if (IOResult <> 0) then
  begin
    closefile(SRCFP);
    WERT := 2;
  end;
  if WERT <> 0 then LZRWentkomprimiere := WERT;
  if WERT <> 0 then EXIT;
  BLOCKREAD(SRCFP, Identifier, SIZEOF(LONGINT), Tmp);
  if (Tmp <> SIZEOF(LONGINT)) then
  begin
    closefile(SRCFP);
    closefile(DSTFP);

    datei_loeschen(ziel);{&SB117: geändert}

    WERT := 3;
  end;
  if WERT <> 0 then LZRWentkomprimiere := WERT;
  if WERT <> 0 then EXIT;
  if (Identifier <> CompIdentifier) then
  begin
    closefile(SRCFP);
    closefile(DSTFP);

    datei_loeschen(ziel);{&SB117: geändert}

    WERT := 4;
  end;
  if WERT <> 0 then LZRWentkomprimiere := WERT;
  if WERT <> 0 then EXIT;
  DSTSize := 16384;
  InSize := SIZEOF(LONGINT);
  OutSize := 0;
  srcbuf := new(pbuffer);
  dstbuf := new(pbuffer);
  while (DSTSize = 16384) do
    begin
      BLOCKREAD(SRCFP, SRCSize, SIZEOF(WORD), Tmp);
    if (Tmp <> SIZEOF(WORD)) then
    begin
      closefile(SRCFP);
      closefile(DSTFP);

      datei_loeschen(ziel);{&SB117: geändert}

      WERT := 5;
    end;
    if WERT <> 0 then LZRWentkomprimiere := WERT;
    if WERT <> 0 then EXIT;
    BLOCKREAD(SRCFP, SRCBuf^[0], SRCSize, Tmp);
    INC(InSize, Tmp + SIZEOF(WORD));
    if (Tmp <> SRCSize) then
    begin
      closefile(SRCFP);
      closefile(DSTFP);

      datei_loeschen(ziel);{&SB117: geändert}

      WERT := 6;
    end;
    if WERT <> 0 then LZRWentkomprimiere := WERT;
    if WERT <> 0 then EXIT;
    DSTSize := Decompression(ADDR(SRCBuf^[0]), ADDR(DstBuf^[0]), SRCSize);
    BLOCKWRITE(DSTFP, DSTBuf^[0], DSTSize, Tmp);
    INC(OutSize, Tmp);
    if (Tmp <> DSTSize) then
    begin
      closefile(SRCFP);
      closefile(DSTFP);

      datei_loeschen(ziel);{&SB117: geändert}

      WERT := 7;
    end;
    if WERT <> 0 then LZRWentkomprimiere := WERT;
    if WERT <> 0 then EXIT;
  end;
  dispose(srcbuf);
  dispose(dstbuf);
  if WERT = 0 then 
  begin
    closefile(SRCFP);
    closefile(DSTFP);
  end;
  LZRWentkomprimiere := WERT;
end;

begin
end.