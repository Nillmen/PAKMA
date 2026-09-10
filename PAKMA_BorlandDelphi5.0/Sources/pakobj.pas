{************************************************
 *             P A K M A  f¸r Windows           *
 *                                              *
 *               Unit PAKOBJ                    *
 ************************************************

 Diese Unit enth‰lt verschiedene Basisobjekte von PAKMA
}

{&CK13: Die Prozedur TVARFELD.INIT_INDIZES sucht Arraydeklarationen jetzt
        auch in KERNINIT.INC, da globalen Variablen inzwischen dort stehen.}
{-----------------énderungen von C.Kahmann bis 9/96--------------
{&CK12a-b: Auswertung des zusÑtzlichen Feldes 'zoomed' fÅr CK11
{&CK11a-n: Bei der Datenspeicherung werden zusÑtzlich die Grî·en der Fenster
     (Hauptfenster, Bereichsgrenzen-, Startwerte-, Editorfenster) mit
     abgespeichert. Um das Speicherformat kompatibel zu halten, werden die
     Zahlenwerte in Text umgewandelt und an die Zeilen 'EndeGRAPH','EndePKP',
     'EndeDat', EndeVar' angehÑngt, die ohnehin schon vorhanden waren.
     Die Programmierung benutzt den folgenden Trick 17, um die Erkennung
     der End-Strings nicht zu behindern: Die Fensterziffern werden zunÑchst
     angehÑngt, dann die OriginallÑnge restauriert. Da die Stringvariable
     stets 255 Zeichen plus LÑngen-Byte speichert, bleiben die Ziffern
     erhalten. Nach der Erkennung wird wieder auf die lange Zeile umgeschaltet.
     Die Hauptfenster-Grî·e wird bei 'EndeGraph' angehÑngt, da dies immer vor-
     handen ist und unabhÑngig von den anderen als Modul ladbaren Unterfenstern
     ist.
{-----------------énderungen von C.Kahmann bis 20.2.95--------------
{&CK7: Es werden jetzt zwei Instanzen vom Objekttyp TVarfeld eingerichtet:
       FELD wie bisher und VARLISTFELD. Beide verwalten zwar genau dieselben
			 Ausgabevariablen, jedoch wird FELD erst beim Start eines Kernprogramms
       aktualisiert, VARLISTFELD jedoch schon bei énderungen im Text- oder
       im Bereichsgrenzen-Editor. Die Ausgabeelemente greifen weiter auf
       FELD zu (so da· auch sinnvolle Werte im Feld stehen), die Dialoge
       jedoch auf VARLISTFELD; Ausgabevariablen kînnen damit schon vor dem
       Programmstart an Ausgabeelemente gebunden werden.
       Da die Dialoge die Werte der Ausgabevariablen nicht brauchen, werden
       hierfÅr auch keine dynamischen Variablen erzeugt.
{&CK7: (5 Stellen) TVarfeld^.init jetzt mit Parameter, um dynamische Variable
       ggf. nicht zu erzeugen
{&CK8: (5 Stellen) Falls die dynamischen Variablen fehlen, werden Zugriffe
       hierauf gesperrt
{&CK9: Einrichtung von VARLISTFELD
{&CK10:Das Variablenfeld wird jetzt mit 0 initialisiert, wenn es erstmalig
       eingerichtet wird bzw. sich nach einer énderung der Ausgabevariablen
       die Gesamtfeldgrî·e Ñndert.
{-----------------énderungen von C.Kahmann bis 6.4.95--------------
{&CK6: TVarfeld^.size wird stets grî·er als Null definiert; bei leerem Feld
       gab es Probleme.

{-----------------énderungen von C.Kahmann bis 30.3.95--------------

{&CK1: Typdeklaration realarray, wird fÅr Compiler-Typwandlung benîtigt}

{&CK2: neues Objekt TVarfeld eingefÅhrt, das die DatenÅbernahme aus dem
			 Kernprogramm managt. Die eingelesenen Daten werden im Heap abgelegt
       und stellen 20 reelle Arrays dar, deren Dimension von den Anforderungen
       des Kernprogramms abhÑngt. TVarfeld enthÑlt Datenfelder fÅr die
       Dimension dieser Arrays, Zeiger auf ihre AnfÑnge und die Gesamtgrî·e
			 der Felder; diese Daten werden beim Einrichten des Objekts mit Hilfe
       der Datei KERNARRY.INC berechnet. Der Lesezugriff auf die Feldvariablen sollte
       Åber die Methode Value(Varnr,Index) erfolgen; sie gewÑhrleistet,
       da· nur auf tatsÑchlich existierende Felder zugegriffen wird und
       bei unzulÑssigen Indizes 0 zurÅckgegeben wird (statt einer Windows-
       Schutzverletzung).}

{&CK3: Definiert das Objekt Feld^ vom Typ TVarfeld.
       Es wird nur einmal angelegt, bei Bedarf werden aber Dimensionen und
       Zeiger neu ermittelt.}

{&CK4: 5 Methoden fÅr das Objekt TVarfeld.
       CONSTRUCTOR Init_Varfeld; bestimmt die Grî·en der 20 Variablenfelder
           und legt diese auf dem Heap an
       DESTRUCTOR Dispose_Varfeld; entfernt die Variablenfelder wieder vom Heap
       PROCEDURE Rekonfigurieren; fÅhrt Dispose_Varfeld und Init_Varfeld
           hintereinander aus, um die Feldstruktur an ein mîglicherweise
           geÑndertes Kernprogramm anzupassen
       PROCEDURE Zuweisung (Quelladr:Pointer); kopiert die Variablenwerte
           aus der Zwischenablage (ab Quelladr) in die Variablenfelder.
					 Etwas trickreich programmiert, weil die TypprÅfung des Compilers
           umgangen werden mu·.
       FUNCTION Value(VarNr, Index:Integer):real48; gibt den INDEX-ten Wert
					 des VARNR-ten Variablenfeldes zurÅck.
           Die Variablenfelder sollten nur mit dieser Methode ausgelesen
           werden, um Fehler zu vermeiden, die bei unzulÑssigen Indizes
           entstehen.}

{&CK5: Initialisierungsteil fÅr die Unit eingefÅhrt, in dem die Objekt-
			 variable Feld^ erstmalig angelegt wird.}


{------------------------------------------------------------------------}

{ ƒnderungen Turtle ab dem 12.4.1995 }

{&TU1: ---: Die Konstante TVariabMax aus PAKGLOB wurde in Variable_MaxAnzahl umbenannt und in der
            PAKCONST definiert}

{------------------------------------------------------------------------}
unit PakObj;

{ $ M 32768, 32768}

interface

uses PakConst, PakGlob, wintypes, winprocs, classes;

type

  PPRect = ^TPRect;
  TPRect = class(TObject)
    Dest: Trect;
    x, y, w, h: Real48;
    procedure ModellPaint(DC: HDC; Bereich: TRect);
  end;

  PIndexArray = ^TIndexArray;
  TIndexArray = array[1..255] of Integer;{%PK2:neu}
  Preal = ^Real48;{%PK2:neu}

  Prealarray = ^RealArray;{&CK1a:neu}
  realArray = array[0..10000] of Real48;{&CK1b:neu}

  PVarfeld = ^TVarfeld;{&CK2:komplett neues Objekt}
  TVarfeld = object
    Size: Integer;
    Inhalt: array[0..Variable_MaxAnzahl] of Prealarray;
    Dimension: array[0..Variable_MaxAnzahl] of Integer;
    VarName: array[0..Variable_MaxAnzahl] of String[entry];{%PK f¸r Variablennamen}
    Indizes: array[0..Variable_MaxAnzahl, 0..2,0..10] of Integer;
    {%Pk2 zur Bestimmung der Indizes der einzelnen Felder}
    constructor Init_Varfeld(Wertfreigabe: Word);{&CK7:Parameter}
    procedure Rekonfigurieren;
    procedure Zuweisung(Quelladr: Pointer);
    function Value(VarNr, Index: Integer): Real48;
    function Zeiger_Auf_Value(VarNr, Index: Integer): Pointer;
    function Get_VarNr(Var_Name: shortstring): Byte;
    function ArrayValue(VarNr: Integer; d: TIndexArray): Real48;{%PK2:neu}
    function ArrayValue_by_Name(Var_Name: shortstring): Real48;{%PK2:neu}
    function Zeiger_auf_ArrayValue(VarNr: Integer; var d: TIndexArray): Pointer;{%PK2:neu}
    function Zeiger_auf_ArrayValue_by_Name(Var_Name: shortstring): Pointer;{Var_Name z.B. 'alpha[5,7,12]'}
    procedure IndexString_to_Array(i_string: String; var d: TIndexArray);
    function IndexArray_to_String(VarNr: Integer; d: TIndexArray): String;
    function trim(s: shortstring): String;{%PK2:neu}
    procedure Init_Indizes;{%PK2:neu ermittelt die Indizes der Arrays}
    procedure Get_VarNames;{%PK2:neu ermittelt Variablenbezeichnungen}
    function Get_Indexlist_by_Varname(Var_name: shortstring): String;{%PK2:neu gibt String mit
          Liste der Startindizes zur¸ck: '[1,1,0,5]'}
    procedure Get_Indexlist_by_Varnum(Var_num: Integer; var d: TIndexArray);
    function Check_Indizes(Var_string: String): Integer;
{Funktion liefert Nummer des ersten Index, welcher definierten Arraybereich ¸berschreitet,
            zur¸ck: z.B. ('alpha[1,378,8,5]')---> 2;}
    function EinIndex_to_MehrIndex(VarNr: Integer; EinIndex: Integer): shortstring;
    function MehrIndex_to_EinIndex(VarNr: Integer; d: TIndexArray): Integer;
    function MehrIndex_to_EinIndex_by_String(VarNr: Integer; dimStr: String): Integer;
    destructor Dispose_Varfeld;
  end;


(*! const
RPRect: tstreamrec=( ObjType : 999;
                        VmtLink : Ofs(TypeOF(TPRect)^);
                        load    : @TPRect.load;
												store   : @TPRect.store); !*)

var 
  feld: PVarfeld;{&CK3:neues Objekt}
  Varlistfeld: PVarfeld;{&CK9:neue  Objektinstanz}

function gross_(Text: shortstring): String;

implementation

uses msutils, sysutils;

function gross_(Text: shortstring): String;
var 
  i: Integer;
  temp: shortstring;{%PK f¸hre temp ein, da Funktion schon Probleme gemacht hat
											 vielleicht hilft's ja}
begin{NurVarName}
  temp := '                                      ';
  temp := Text;
  for i := 1 to length(temp) do temp[i] := UpCase(temp[i]);
  gross_ := temp;
end;{NurVarName}

{&CK11a}
function fensterstring(test: String; fenster: TTRect): String;
var 
  temp, num: String[40];
begin
  str(fenster.left: 4,num);
  temp := test + 'X' + num;
  str(fenster.top: 4,num);
  temp := temp + 'Y' + num;
  str(fenster.Width: 4,num);
  temp := temp + 'W' + num;
  str(fenster.Height: 4,num);
  temp := temp + 'H' + num;
  fensterstring := temp + 'Z' + chr(48 + Ord(fenster.zoomed));{&CK12a:neue Zeile}
end;

{&CK11b}
procedure fensterrect(line, test: shortstring; var fenster: TTRect);
var 
  p: Byte;
  e: Integer;
begin
  p := pos(test, line);
  if p = 0 then fenster.Width := 0
  else 
  begin
    Delete(line, 1,p + length(test) - 1);
    p := pos('X', line);
    val(copy(line, p + 1,4), fenster.left, e);
    p := pos('Y', line);
    val(copy(line, p + 1,4), fenster.top, e);
    p := pos('W', line);
    val(copy(line, p + 1,4), fenster.Width, e);
    p := pos('H', line);
    val(copy(line, p + 1,4), fenster.Height, e);
    p := pos('Z', line);
    fenster.zoomed := (line[p + 1] = '1');{&CK12b:neue Zeile}
  end;
end;



{&CK4: 5 Methoden fÅr das Objekt TVarfeld}

procedure TVarfeld.Zuweisung(Quelladr: Pointer);
  procedure Freie_Zuweisung(var Ziel, Quelle; Anzahl: Integer);
  type 
    bytearray = array[1..60000] of Byte;
  var 
    i: Integer;
  begin
    for i := 1 to Anzahl do bytearray(Ziel)[i] := bytearray(Quelle)[i];
  end;
begin
  Freie_Zuweisung(Inhalt[0]^, Quelladr^, size);
end;


function TVarfeld.Value(VarNr, Index: Integer): Real48;
begin
  if (Dimension[VarNr] <> 0) and (VarNr > 0) and (VarNr <= Variable_MaxAnzahl) and (Dimension[VarNr] > Index) and (Size <> 0){&CK8:neue AND-Klausel} then Value := Inhalt[VarNr]^[Index]
  else Value := 0;
end;

function TVarfeld.Zeiger_Auf_Value(VarNr, Index: Integer): Pointer;
begin
  if (Dimension[VarNr] <> 0) and (VarNr > 0) and (VarNr <= Variable_MaxAnzahl) and (Dimension[VarNr] > Index) and (Size <> 0){&CK8:neue AND-Klausel} then Zeiger_Auf_Value := @(Inhalt[VarNr]^[Index])
  else Zeiger_Auf_Value := NIL;
end;

function TVarfeld.Get_VarNr(Var_Name: shortstring): Byte;
var 
  p, index: Integer;
  namemerk: shortstring;
begin{TVarfeld.Get_VarNr}
	var_name := getonlyvarname(gross(var_Name));
	index := 0;
	for p := 1 to Variable_MaxAnzahl do
	begin
		namemerk := VarName[p];
		{ writeln(namemerk);}
		namemerk := getonlyvarname(gross(namemerk));
		if Var_Name = namemerk then index := p;
  end;
  Get_VarNr := index;
end;{TVarfeld.Get_VarNr}

function TVarfeld.ArrayValue(VarNr: Integer; d: TIndexArray): Real48;
var 
  i, Anzahl_Komponenten, Index: Integer;
begin
  try
    if Dimension[VarNr] > 1 then 
    begin
      Anzahl_Komponenten := Indizes[VarNr, 0,0];
      index := d[1] - Indizes[VarNr, 1,1];
      for i := 2 to Anzahl_Komponenten do index := index * Indizes[VarNr, 0,i] + d[i] - Indizes[VarNr, 1,i];
    end
    else index := 0;
    if (Dimension[VarNr] <> 0) and (VarNr > 0) and (VarNr <= Variable_MaxAnzahl) and (Dimension[VarNr] > Index) and (Size <> 0){&CK8:neue AND-Klausel} then ArrayValue := Inhalt[VarNr]^[Index]
    else ArrayValue := 0
      except 
        on erangeerror do arrayvalue := 0;
  end;
end;

function TVarfeld.Zeiger_auf_ArrayValue(VarNr: Integer; var d: TIndexArray): Pointer;
var 
  i, Anzahl_Komponenten, Index: Integer;
begin
  if Dimension[VarNr] > 1 then 
  begin
    Anzahl_Komponenten := Indizes[VarNr, 0,0];
    index := d[1] - Indizes[VarNr, 1,1];
    for i := 2 to Anzahl_Komponenten do index := index * Indizes[VarNr, 0,i] + d[i] - Indizes[VarNr, 1,i];
  end
  else index := 0;

  if (Dimension[VarNr] <> 0) and (VarNr > 0) and (VarNr <= Variable_MaxAnzahl) and (Dimension[VarNr] > Index) and (Size <> 0){&CK8:neue AND-Klausel} then
    Zeiger_auf_ArrayValue := @(Inhalt[VarNr]^[Index])
  else Zeiger_auf_ArrayValue := NIL;
end;

{*********************************************}
procedure TVarfeld.IndexString_to_Array(i_string: String; var d: TIndexArray);
var 
  p, p2, i, ind, code: Integer;
  zahlstr: shortstring;
begin{TVarfeld.IndexString_to_Array}
	for i := 1 to 10 do d[i] := 0;
	p := pos('=', i_string);
	if p > 0 then Delete(i_string, p, length(i_string));
  i_string := trim(i_string);	
	p := pos('[', i_string);
  if (p > 0) then 
  begin 
    Delete(i_string, 1,p);
    {p:=0;}
  end;
  p2 := pos(']', i_string);
  if (p2 < 2) then p2 := 0;
  Delete(i_string, p2, length(i_string));
  i_string := i_string + ',';
  i := 1;
  while ((p > 0) and (i < 11) and (p2 > 0)) do
  begin
    p := pos(',', i_string);
    if (p = 0) then p := pos('[', i_string);
    zahlstr := trim(copy(i_string, 1,p - 1));{%PK 30}
    val(zahlstr, ind, code);
    if code <> 0 then {Messagedlg(handle,'Fehler bei TVarfeld.IndexString_to_Array!','Fehler!',MB_OK)};
    {%PK 30 rekursiver Aufruf, wenn in Variablaenindizes wieder Variable vorkommt}
    {if (ind=0) and (Upcase(zahlstr[1]) in ['A'..'Z']) then ind:=round(Arrayvalue_by_Name(zahlstr));}
{vor¸bergehend wieder auskommentiert,
			besser w‰re iterative Lˆsung}
    d[i] := ind;
    Delete(i_string, 1,p);
    i := i + 1;
  end;
end;{TVarfeld.IndexString_to_Array}

function TVarfeld.IndexArray_to_String(VarNr: Integer; d: TIndexArray): String;
var 
  i: Integer;
  _Str, zahlstr: shortstring;
begin{TVarfeld.IndexArray_to_String}
  if (VarNr <= 0) or (VarNr >= Variable_MaxAnzahl) then
  begin
    _Str := '[';
    for i := 1 to Indizes[VarNr, 0,0] do
    begin
      Str(d[i]: 5,zahlstr);
      _Str := _Str + trim(zahlstr) + ',';
    end;
    Delete(_Str, length(_Str), 1);
    _Str := _Str + ']';
    IndexArray_to_String := _Str;
  end
  else IndexArray_to_String := '';
end;
{TVarfeld.IndexArray_to_String}
{*********************************************}


function TVarfeld.ArrayValue_by_Name(Var_Name: shortstring): Real48;{Var_Name z.B. 'alpha[5,7,12]'}
var 
  p, i, Index: Integer;
  VarNr: Byte;
  Var_N: shortstring;
  d: TIndexArray;
begin{TVarfeld.ArrayValue_by_Name}
  VarNr := Get_VarNr(Var_Name);
  { writeln(varnr,'  :  ',var_name);}
  for i := 1 to 10 do d[i] := 0;
  if Dimension[VarNr] > 1 then IndexString_to_Array(Var_Name, d);
  ArrayValue_by_Name := ArrayValue(VarNr, d);
end;{TVarfeld.ArrayValue_by_Name}

function TVarfeld.Zeiger_auf_ArrayValue_by_Name(Var_Name: shortstring): Pointer;{Var_Name z.B. 'alpha[5,7,12]'}
var 
  p, i, Index: Integer;
  VarNr: Byte;
  Var_N: shortstring;
  d: TIndexArray;
begin{TVarfeld.Zeiger_auf_ArrayValue_by_Name}
  VarNr := Get_VarNr(Var_Name);
  for i := 1 to 10 do d[i] := 0;
  if Dimension[VarNr] > 1 then IndexString_to_Array(Var_Name, d);
  Zeiger_auf_ArrayValue_by_Name := Zeiger_auf_ArrayValue(VarNr, d);{Hier wird ein Pointer ¸bergeben}
end;{TVarfeld.Zeiger_auf_ArrayValue_by_Name}


procedure TVarfeld.Rekonfigurieren;
begin
  Dispose_Varfeld;
  Init_Varfeld(Size);{&CK7:Parameter}
end;


destructor TVarfeld.Dispose_Varfeld;
begin
  if Size > 0 then Freemem(Self.Inhalt[0], Self.size);{&CK8: neue Bedingung}
end;


constructor TVarfeld.Init_Varfeld(Wertfreigabe: Word);{&CK7:Parameter}
var 
  Source: textfile;
  zeile: shortstring;
  i, index, err, oldsize: Integer;{&CK10:oldsize eingefÅgt}
begin
  index := 1;
  assignfile(Source, run_arrayfile);
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then 
  begin
    while not EOF(Source) and (index <= Variable_MaxAnzahl) do
    begin
      readln(Source, zeile);
      val(copy(zeile, 15,6), Dimension[Index], err);
      inc(index);
    end;
    closefile(Source);
  end;
  for i := Index to Variable_MaxAnzahl do Dimension[i] := 0;
  Dimension[0] := 0;
  Oldsize := Size;{&CK10:neue Zeile}
  Size := 0;
  if Wertfreigabe <> 0 then 
  begin{&CK7:neue Abfrage}
    for Index := 0 to Variable_MaxAnzahl do Size := Size + Dimension[Index] * sizeof(Real48);
    if Size = 0 then Size := sizeof(Real48);{&CK6: neue Zeile gegen Probleme bei leerem Feld}
    getmem(Inhalt[0], Size);
    if OldSize <> Size then fillchar(Inhalt[0]^, size, 0);{&CK10:neue Zeile}
  end;
  for Index := 1 to Variable_MaxAnzahl do Inhalt[Index] := Prealarray(PChar(Inhalt[Index -1]) + Sizeof(Real48) * Dimension[Index -1]);
  Get_VarNames;{%PK2 um Variablennamen zu lesen}
  Init_Indizes;{%PK2 um Indizes der ¸bergebenen Felder zu ermitteln}

{  writeln('------------------------------------------------------------------');
	for Index:=1 to Variable_MaxAnzahl do
			writeln('NR:',index:3,'   Var_Name: ',
			Get_Indexlist_by_Varname(VarName[Index]):15,'   Dimension: ',Dimension[Index]);}
end;

function TVarfeld.trim(s: shortstring): String;
begin
{&CK3: While-Schleifen nur bedingt ausfÅhren, da gewisse Nullstrings zu
       Absturz fÅhren kînnen!
       spÑtere Einsicht: Absturz passierte trotzdem. énderung war insofern
       unnîtig. Ich halte sie trotzdem fÅr sinnvoll.}
  if length(s) > 0 then
  begin
    while (s[1] = ' ') and (length(s) > 0) do s := COPY(s, 2,length(s) - 1);
    while (s[length(s)] = ' ') and (length(s) > 0) do s := COPY(s, 1,length(s) - 1);
  end;
  trim := s;
end;

{%PK2 ermittelt die Indizes der Arrays}
procedure TVarfeld.Init_Indizes;
  procedure expand_vardefinition(l: shortstring);
    {zur Ernittlung der Feldnamen mit zugehˆrigen Indizes}
  var 
    p, p2, s: Integer;
    e0, e1, err, elementzahl: Integer;
    j1, j2, indi, namel, i, ii: Integer;
    Indexinfo: array[0..2,0..10] of Integer;
    Name, namen: shortstring;
  begin
    l := trim(l);
    if copy(l, 8,4) <> 'var ' then exit;
    Delete(l, 1,11);
    repeat
      for j1 := 0 to 2 do for i := 0 to 10 do Indexinfo[j1, i] := 0;
      p := pos(':', l);
      namen := copy(l, 1,p - 1) + ' ';
      l := trim(copy(l, p + 1,length(l)));
      if copy(l, 1,5) = 'array' then 
      begin
        p := pos('[', l);
        Delete(l, 1,p);
        elementzahl := 1;
        ii := 0;
        repeat
          inc(ii);
          p := pos(']', l);
          p2 := pos(',', l);
          if (p2 = 0) or (p2 > p) then p2 := p;
          s := pos('..', l);
          val(trim(copy(l, 1,s - 1)), e0, err);
          if err <> 0 then elementzahl := 0;
          val(trim(copy(l, s + 2,p2 - s - 2)), e1, err);
          if err <> 0 then elementzahl := 0;
          Indexinfo[0,ii] := e1 - e0 + 1;
          Indexinfo[1,ii] := e0;
          Indexinfo[2,ii] := e1;
          elementzahl := elementzahl * (e1 - e0 + 1);
          Delete(l, 1,p2);
        until p = p2;{kein Komma mehr}
        for i := 0 to 2 do Indexinfo[i, 0] := ii;{Anzahl der Indizes wird in 0-te Komponente geschrieben}
        l := trim(l);
        {        if copy(l,1,3)<>'of ' then elementzahl:=0;}
        l := trim(copy(l, 3,length(l)));
        {        if copy(l,1,4)<>'real' then elementzahl:=1;}
        for i := 1 to Variable_MaxAnzahl do 
        begin
          Name := trim(VarName[i]);
          p := pos(Name, namen);
          namel := length(Name);
{ p2:=length(namen);
            namel:=length(name);
            indi:=p+namel+0;
            if (p>0) and (p2>indi) then
                if (namen[indi] in [' ',',','.']) then}
          if (p > 0) and (namen[p + namel + 0] in [' ', ',', '.']) then for j1 := 0 to 2 do for j2 := 0 to 10 do Indizes[i, j1, j2] := Indexinfo[j1, j2];
        end;
      end;
      p := pos(';', l);
      Delete(l, 1,p);
    until p = 0;
  end;
var 
  Source: textfile;
  zeile, zeil: shortstring;
  p, p2, i, j1, j2, index, err: Integer;
begin
  for i := 1 to Variable_MaxAnzahl do for j1 := 0 to 2 do for j2 := 0 to 10 do Indizes[i, j1, j2] := 0;

  assignfile(Source, run_varfile);
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then 
  begin
    while not EOF(Source) do
    begin
      readln(Source, zeile);
      expand_vardefinition(zeile);{Routine, die die Indizes aus dem temp.dwk-File holt,
         mit den Variablennamen vergleicht, und im Bedarfsfall die Indizes bestimmt
         (wenn Feld im Ausgabebefehl von Kern.inc steht)}
    end;
    closefile(Source);
  end;
  assignfile(Source, run_initfile);{&CK13: ab hier dasselbe nochmal fÅr zweite Datei!}
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then 
  begin
    while not EOF(Source) do
    begin
      readln(Source, zeile);
      expand_vardefinition(zeile);
    end;
    closefile(Source);
  end;
end;{TVarfeld.Init_Indizes}



procedure TVarfeld.Get_VarNames;{%PK2 ermittelt Variablenbezeichnungen}
var 
  Source: textfile;
  zeile, vname: shortstring;
  i, index, err: Integer;
begin
  index := 1;
  assignfile(Source, range_wrkfile);
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then 
  begin
    readln(Source, zeile);{Erste Zeile des Files unwichtig, enth‰lt keine Variable}
    while not EOF(Source) and (index <= Variable_MaxAnzahl) do
    begin
      readln(Source, zeile);
      vname := copy(zeile, 1,entry);
      VarName[Index] := trim(vname);
      inc(index);
    end;
    closefile(Source);
  end;
  for i := Index to Variable_MaxAnzahl do VarName[i] := '';
end;{TVarfeld.Get_VarNames}

{%PK2:neu gibt shortstring mit Liste der Startindizes zur¸ck: z.B. '[1,1,0,5]'}
function TVarFeld.Get_Indexlist_by_Varname(Var_name: shortstring): String;
var
  _str2: shortstring;
  _str, _Str1: String[entry];
  index, i: Integer;
begin{TVarfeld.Get_Indexlist_by_Varname}
  Var_name := trim(Var_name);
  index := 0;
  for i := 1 to Variable_MaxAnzahl do
  begin
    {writeln(var_name,'  :  ',varname[i]);}
    if gross_(var_name) = gross_(Varname[i]) then index := i;
  end;
  {writeln(var_name,'  :  ',varname[index]);}
  _Str := '';
  if index > 0 then _Str := Var_name;
  if Dimension[index] > 1 then
  begin
    _Str := _Str + '[]';
(*  for i:=1 to Indizes[index,0,0] do
		begin
{    Str(Indizes[index,1,i],_Str1);
		_Str1:=trim(_Str1);}
		Str(Indizes[index,1,i],_Str2);
		_Str2:=trim(_Str2);
		_Str1:=copy(_Str2,1,entry);
		_Str:=_Str+_Str1;
		if i<Indizes[index,0,0] then _Str:=_Str+','
												else _Str:=_Str+']';
		end;*)
  end;
  Get_Indexlist_by_Varname := _Str;
end;{TVarfeld.Get_Indexlist_by_Varname}

procedure TVarFeld.Get_Indexlist_by_Varnum(Var_num: Integer; var d: TIndexArray);
var
  {index,}i: Integer;
begin{TVarfeld.Get_Indexlist_by_Var_num}
  for i := 1 to 10 do d[i] := 0;
  {if index>0 then _Str:=Var_name;}
  if Dimension[Var_num] > 1 then for i := 1 to Indizes[Var_num, 0,0] do d[i] := Indizes[Var_num, 1,i];
end;{TVarfeld.Get_Indexlist_by_Var_num}

function TVarFeld.Check_Indizes(Var_string: String): Integer;
{Funktion liefert Nummer des ersten Index, welcher definierten Arraybereich ¸berschreitet,
  zur¸ck: z.B. ('alpha[1,378,8,5]')---> 2;
  falls zwei 'n' als Laufindex angegeben sind wird die IndexNummer des zweiten n
  als Fehlerwert zur¸ckgegeben. z.B: ('alpha[n,2,n,1]')---> 3
  Diese Funktion wird von Dialogen aufgerufen, die bei Indexbestimmung durch den Anwender
  auf g¸ltige Indizes ¸berpr¸fen.}
var
  zweites_n: Boolean;
  j, i, VarNr, fehlind,
  p, p2, ind, code: Integer;
  zahlstr: shortstring;
begin{TVarFeld.Check_Indizes}
  Var_string := trim(Var_string);
  VarNr := Get_VarNr(Var_string);
  p2 := pos(']', Var_string);
  Delete(Var_string, p2, length(Var_string));
  Var_string := trim(Var_string) + ',';
  p := pos('[', Var_string);
  if (p >= p2 - 1) then p2 := 0;
  if (p = 0) or (p2 = 0) or (VarNr = 0) then Check_indizes := -1
  else
  begin
    fehlind := 0;
    j := 1;
    zweites_n := False;
    repeat
      Var_string := trim(copy(Var_string, p + 1,length(Var_string)));
      p := pos(',', Var_string);
      if p > 0 then zahlstr := copy(Var_string, 1,p - 1);
      Delete(Var_string, 1,p);
      if zahlstr <> 'n' then
      begin
        val(zahlstr, ind, code);
        if code <> 0 then writeln('Fehler bei TVarfeld.Check_Indizes!');
        {Messagedlg(handle,'Fehler bei TVarfeld.Check_Indizes!','Fehler!',MB_OK);}
        if ((ind < Indizes[VarNr, 1,j]) or (ind > indizes[VarNr, 2,j])) and (fehlind = 0) then fehlind := j;
      end
      else 
      begin
        if (zweites_n) and (fehlind = 0) then fehlind := j;
        zweites_n := True;
      end;
      j := j + 1;
    until p = 0;
    Check_Indizes := fehlind;
  end;
end;{TVarfeld.Check_Indizes}

function TVarfeld.EinIndex_to_MehrIndex(VarNr, EinIndex: Integer): shortstring;
{rechnet von EinkomponentenIndex auf mehrkomponentigen Index um und gibt
 shortstring mit VarName+Indizes zur¸ck: (5,28)-> 'alpha[2,3,4]'}
var 
  i, Anzahl_Komponenten, ind: Integer;
  Str1, Strdim: shortstring;
  d: TIndexArray;
begin{TVarfeld.EinIndex_to_MehrIndex}
  if (VarNr <= 0) and (VarNr > Variable_MaxAnzahl) then
  begin
    for i := 1 to 10 do d[i] := 0;
    Str1 := trim(VarName[VarNr]);
    Anzahl_Komponenten := Indizes[VarNr, 0,0];
    ind := EinIndex;{f¸r null-indizierten linearen Index}
    {  (ind:=index-1, f¸r 1-indizierten linearen Index)}
    for i := Anzahl_Komponenten downto 1 do
    begin
      d[i] := Indizes[VarNr, 1,i] + (ind mod Indizes[VarNr, 0,i]);
      ind := ind div Indizes[VarNr, 0,i];
    end;
    Strdim := IndexArray_to_String(VarNr, d);
    EinIndex_to_MehrIndex := Str1 + trim(Strdim);
  end
  else EinIndex_to_MehrIndex := '';
end;{TVarfeld.EinIndex_to_MehrIndex}

function TVarfeld.MehrIndex_to_EinIndex(VarNr: Integer; d: TIndexArray): Integer;
{rechnet mehrkomponentigen ArrayIndex in Einkomponentigen um und gibt integer zur¸ck:
 (5,[2,3,4])-> 28}
var 
  i, Anzahl_Komponenten, Index: Integer;
  fehler: Boolean;
begin{TVarfeld.MehrIndex_to_EinIndex}
  begin
    fehler := False;
    if Dimension[VarNr] > 1 then 
    begin
      Anzahl_Komponenten := Indizes[VarNr, 0,0];
      index := d[1] - Indizes[VarNr, 1,1];
      for i := 2 to Anzahl_Komponenten do if (d[i] <= Indizes[VarNr, 2,i]) and (d[i] >= Indizes[VarNr, 1,i]) then index := index * Indizes[VarNr, 0,i] + d[i] - Indizes[VarNr, 1,i]
      else fehler := True;
    end
    else index := 0;
    if (Dimension[VarNr] <> 0) and (VarNr > 0) and (VarNr <= Variable_MaxAnzahl) then if fehler then MehrIndex_to_EinIndex := 32000
      else MehrIndex_to_EinIndex := Index
    else MehrIndex_to_EinIndex := 0
  end;
end;{TVarfeld.MehrIndex_to_EinIndex}

function TVarfeld.MehrIndex_to_EinIndex_by_String(VarNr: Integer; dimStr: String): Integer;
var 
  i: Integer;
  d: TIndexArray;
begin
  for i := 1 to 10 do d[i] := 0;
  IndexString_to_Array(dimStr, d);
  MehrIndex_to_EinIndex_by_String := MehrIndex_to_EinIndex(VarNr, d);
end;

{IMPLEMENTATION}

{**********************}
{*    TPRect          *}
{**********************}

procedure TPRect.ModellPaint(DC: HDC; Bereich: Trect);
var 
  Pinsel, alterPinsel: HBrush;
begin{ModellPaint}
  Pinsel := Schraff_Brush;
  alterpinsel := SelectObject(DC, Pinsel);
  rectangle(DC, bereich.left, bereich.top, bereich.right, bereich.bottom);
  SelectObject(DC, alterpinsel);
end;{ModellPaint}

end.