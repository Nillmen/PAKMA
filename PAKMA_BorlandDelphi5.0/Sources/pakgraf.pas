{************************************************
 *             P A K M A  f¸r Windows           *
 *                                              *
 *               Unit PAKGRAF                   *
 ************************************************
{ Diese Unit stellt das Objekt Grafendarstellung zur Verf¸gung
}

{&CK20ab: Variablenwert ID_NEUGRAF verhindert Verbindung mit dem vorigen
        Punkt des Grafen
{&CK19: Status der zu zeichnenden Graphen der Graphenliste mu· beim Laden
        eines Projekts initialisiert werden, sonst érger mîglich, wenn
        Anzeige mehrerer DurchlÑufe verwendet wird.}
{&SB1: Zwischengespeicherte Bildschirmausgaben und transparenter Text}
{&SB4: richtige Position der y-Achse, wenn Ursprung nicht links}
{&SB5: Graphen lˆschen w‰hrend des Projekts}
{&SB29: belegten Arbeitsspeicher wieder freigeben}
{&SB31: keine Verbindungslinie zeichnen, wenn Graph neu beginnen soll}
{&SB35: Neu Zeichnen funktioniert nun auch bei Graphen richtig}
{&SB40*: Verbesserungen von Fehlern von Pakma 2.5.13; * steht f¸r a-...}
{&SB58*: Verbesserungen von Fehlern von Pakma 2.5.23; * steht f¸r a-...}
{&SB71: Graphenauswahl bleibt beim Zeichnen von abgelegten Graphendaten erhalten}

{&CK18a-b: korrigiert wilde Graphen bei F3-Bildauffrischung
{&CK17: seltene Absturzursache aufgrund unvollstÑndiger StringprÅfung beseitigt}
{&VU Phan 00-02: Neue Zeilen f¸r fremsprachige Version}

{-----------------énderungen von C.Kahmann  bis 7/97   --------------

&CK16: rekursive Funktion ZExp(x):=10 hoch x ersetzt durch Konstanten-Array.
&CK15a-g: Absturz bei Autoskalierung von Grafen wird abgefangen, wenn auf-
        grund fehlender Daten keine Autoskalierung mîglich ist.


{&CK14a-d: Grafenfenster kann wÑhrend des Programmlaufs gelîscht werden, indem
				varvalue[0] den real48-Wert id_cleargraf erhÑlt.}

{&CK13: 6 Bezeichner fÅr Resourcen nach PAKCONST verschoben}



{%B6 Richtige Anzahl von Variablen f¸r die Ablagen bestimmen
	siehe auch PakMain.pas}
{%B7 Definition einer Variablen Temp_Status[1..max] um aus der Ablage
			heraus besser zeichnen zu kˆnnen. siehe unten}

{&CK1: Funktion 'truncieren' entfernt und in Unit 'Msutils' verschoben,
       damit sie auch von Unit 'Pakbalk' verwendet werden kann}

unit pakgraf;

interface

uses pakconst, pakglob, wintypes, winprocs, elemente, msutils, forms, controls, sysutils, dialogs, graphics, febenen, anielemuebersicht, fneueelemente;

const
	offset_xachse = 0;
  offset_yachse = 10;
  offset_typ = 20;
  offset_zfarbe = 30;
  offset_afarbe = 40;
  offset_graflist = 100;
  id_undefiniert = 1.15511e-30;{&CK15a: neue Konstante. Wert frei erfunden.}

  {&CK13: 6 Bezeichner fÅr Resourcen nach PAKCONST verschoben}

  max = 20;

  maxvars = variable_maxanzahl;{&SB100: ge‰ndert}

  breite = 5;
  breite_bemassung = 50;
  hoehe_bemassung = 10;
  rand = 10;
  {&VU Phan 00: automatische ‹bersetzung von Graphenfarben und -typen}
  Farb_list1 = 'schwarz  ,rot      ,blau     ,gelb     ,gr¸n     ,turquois ,violett  ,weiﬂ     ';
  Farb_list2 = 'black    ,red      ,blue     ,yellow   ,green    ,turquoise,violet   ,white    ';
  Farb_list3 = 'noir     ,rouge    ,bleu     ,jaune    ,vert     ,turquois ,violet   ,blanc    ';
  Typ_list1 = 'Linien    ,L. m. P.  ,Punkte    ,Dreiecke  ,Rechtecke ,Kreuze    ,Staebe    ,Kreise    ';
  Typ_list2 = 'Lines     ,L. w. P.  ,Points    ,Triangles ,Rectangles,Crosse    ,Sticks    ,Circle    ';
  Typ_list3 = 'Lignes    ,L. a. P.  ,Points    ,Triangles ,Rectangles,Croix     ,Barres    ,Cercles   ';

var 
  anz_aus: Integer;{Anzahl der Variablen im Ausgabe-Befehl, siehe PAKMAIN} {&CK18a:neu}

type
  grafen = record
    xachse, yachse: Word;
    zfarbe, afarbe: Longint;
    xmin, ymin, xmax, ymax, fx, fy,
    xrmin, yrmin, xrmax, yrmax, x_, y_: Real48;
    yd_: array[1..4] of Real48;
    status: Boolean;
    xname, yname, xbez, ybez: shortstring;
    typ, xursprung, yursprung, xnull, ynull: Smallint;
    ursprung: tpoint;
  end;

  PGraphEigenRec = ^TGraphEigenRec;
  TGraphEigenRec = record
    GraphAuswahl: array[1..max] of Boolean;
    show_last_version,
    show_all_version,
    show_f,
    show_diff1,
    show_diff2,
    show_integral,
    show_average,
    scale_x,
    scale_y,
    standard_typ,
    standard_col: Boolean;
	end;


  pgrafenfenster = ^grafenfenster;
  grafenfenster = object(TBasisAusgabe)
    eigen: TGraphEigenRec;
    maxvar, anzgraf: Word;
    running, First, standard, standard_typ, standard_color: Boolean;
    graf_data: array[1..max] of grafen;
    startpunkt_x, startpunkt_y, endpunkt_x, endpunkt_y: array[1..3] of Real48;
    startpunkt_ok, endpunkt_ok: array[1..3] of Boolean;
    Temp_Status: array[1..max] of Boolean;{%B7}
    darstellung: array[1..5] of Boolean;
    {&&:neu} graf_ident: array[1..max] of Smallint;
    TheFont, TheBoldFont: HFont;
    {&&:neu} HElement: HWnd;
    constructor Init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
    function WinWidth: Integer;
    function WinHeight: Integer;
    procedure GetVarData;
    procedure GetMaxVar;{%B6 Neue Procedure}
    function nullpunkt_x(g: grafen): Integer;
    function nullpunkt_y(g: grafen): Integer;
    function xk(nr: Byte; xr: Real48): Integer;
    function yk(nr: Byte; yr: Real48): Integer;
    procedure punkt(DC: HDC; n: Word; x, y: Integer);
    procedure kreuz(DC: HDC; n: Word; x, y: Integer);
		procedure kreis(DC: HDC; n: Word; x, y: Integer);
		procedure dreieck(DC: HDC; n: Word; x, y: Integer);
		procedure rechteck(DC: HDC; n: Word; x, y: Integer);
		procedure stab(DC: HDC; n: Word; x, y: Integer);
		procedure update_chart(DC: HDC; first_to_draw: Boolean);
		procedure Zeichne_animation(DC: HDC); virtual;
		procedure Draw_koordinatensystem(PaintDC: HDC);
		procedure grafen_einrichten;
		function y_Achse(g: grafen): Integer;{&SB4:neu}

		function x_Achse(g: grafen): Integer;{&SB112:neu}

		procedure Zeichnen(PaintDC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		//{&&:neu}          PROCEDURE CheckMaxMin(Var Min, Max : real48);
		procedure CheckGrenzen(var Min, Max: Real48);
		procedure save_new_range(n: Integer; min, max: Real48);
		procedure scale_x;
		procedure scale_y;
		procedure scale_both;
		procedure ausgabenInit;
		function Eigenschaften(ap: TForm): Boolean; virtual;
		function Give_Scale(x_Bez, y_bez, bez: shortstring; var x0, y0: Integer): Real48;

		procedure Element_Kopieren(var P: PElement); virtual;
		procedure setze_referenz_2(ref_p: TVerb_punkt; var vpos: PPoint); virtual;
		procedure verschiebe_rel_nullpunkt; virtual;
		procedure Zeichne_marken(DC: HDC); virtual;
		procedure Loesche_marken(DC: HDC); virtual;
	end;

procedure moveto(dc: hdc; x, y: Integer);
procedure CheckMaxMin(var min, max: Real48);{&&:neue Prozedur}

implementation

uses pakmain, fpakout, fdebug, relem, feigengraph;

procedure moveto(dc: hdc; x, y: Integer);
begin
  movetoex(dc, x, y, NIL);
end;

procedure umbenennen(s, d: shortstring);
var 
  fs, fd: file;
  e: Integer;
begin
  assignfile(fs, s);
  {$I-} reset(fs);{$I+}
  if ioresult = 0 then
  begin
    closefile(fs);
    assignfile(fd, d);
    rewrite(fd);
		closefile(fd);

    datei_loeschen(d);{&SB117: ge‰ndert}

    {$I-} rename(fs, d);{$I+}
    e := ioresult;
  end;
end;

{&CK1: Funktion 'truncieren' entfernt und in Unit 'Msutils' verschoben,
			 damit sie auch von Unit 'Pakbalk' verwendet werden kann}

{**********************}
{*    Grafenfenster   *}
{**********************}

constructor Grafenfenster.Init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);

var 
  c: Integer;
  mylogfont: TLogFont;
  h: shortstring;
  Clear: Boolean;
begin
  TBasisAusgabe.Init(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  typ := ed_graph;
  for c := 1 to 3 do
  begin
		Startpunkt_x[c] := 0;
		Startpunkt_y[c] := 0;
    Endpunkt_x[c] := 0;
    Endpunkt_y[c] := 0;
    Startpunkt_ok[c] := False;
    Endpunkt_ok[c] := False;
  end;
  for c := 1 to maxvars do varvalue[c] := 0;
  for c := 2 to 5 do darstellung[c] := False;
  darstellung[1] := True;
  running := False;
  standard_typ := True;
  standard_color := True;
  draw[0] := True;
  draw[1] := False;
  draw[2] := False;
  draw[3] := False;
  draw[4] := False;
  with eigen do
  begin
    show_f := True;
    show_diff1 := False;
    show_diff2 := False;
    show_integral := False;
    show_average := False;
    scale_x := False;
    scale_y := False;
  end;

	for c := 1 to max do graf_ident[c] := 0;{&&:neue Zeile}
  maxvar := 0;
  anzgraf := 0;
  (*	GetVarData;*)
  with mylogfont do
  begin
    lfHeight := hoehe_bemassung;
    lfWidth := 0;
    lfEscapement := 0;
    lfOrientation := 0;
    lfWeight := fw_normal;
    lfItalic := 0;
    lfUnderline := 0;
    lfStrikeOut := 0;
    lfCharSet := ANSI_CharSet;
    lfOutPrecision := Out_Default_Precis;
    lfClipPrecision := Clip_Default_Precis;
    lfQuality := Default_Quality;
    lfPitchAndFamily := Variable_Pitch or ff_Swiss;
    StrCopy(@lfFaceName, 'Helv');
  end;
  TheFont := CreateFontIndirect(mylogfont);
  mylogfont.lfWeight := fw_bold;
  mylogfont.lfHeight := truncieren(hoehe_bemassung * 2);
  TheBoldFont := CreateFontIndirect(mylogfont);
  for c := 1 to max do with graf_data[c] do
    begin
			status := False;
      xbez := '';
      ybez := '';
    end;
end;

function grafenfenster.WinWidth: Integer;
begin
  WinWidth := endpos.x - startpos.x;
end;

function grafenfenster.WinHeight: Integer;
begin
  WinHeight := endpos.y - startpos.y;
end;

procedure grafenfenster.GetVarData;

var 
  Source, range: textfile;
  c, err, laenge: Integer;{&&:laenge ist neu}
  line, typname, farbname, temp, temp2, temp3: shortstring;
  mstr: array[0..80] of Char;
  str: array[0..2 * entry + 4] of Char;
  TD: PChar;{&&:neu}
begin
  assignfile(Source, graphdat_file);
  {$I-} reset(Source);{$I+}
	if ioresult = 0 then
  begin
    c := 0;
    {    maxvar:=0;}
    while not EOF(Source) do
    begin
      readln(Source, line);
      INC(c);
      {      Inc(maxvar); }
      with graf_data[c] do
      begin
        temp := COPY(line, 1,entry);
        xbez := trim(temp);
        temp := COPY(line, entry + 1,entry);
        ybez := trim(temp);
        temp := COPY(line, 2 * entry + 1,entry);
        temp := trim(temp);
        typname := big(temp);
        typ := 7;

        if (typname = 'POINTS') or (typname = 'PUNKTE') then typ := 1;
        if (typname = 'CROSSES') or (typname = 'KREUZE') then typ := 2;
        if (typname = 'STICKS') or (typname = 'STAEBE') then typ := 3;
        if (typname = 'CIRCLES') or (typname = 'KREISE') then typ := 4;
        if (typname = 'RECTANGLES') or (typname = 'RECHTECKE') then typ := 5;
        if (typname = 'TRIANGLES') or (typname = 'DREIECKE') then typ := 6;
        if (typname = 'LINES') or (typname = 'LINIEN') then typ := 7;
        if (typname = 'L. W. P.') or (typname = 'L. M. P.') then typ := 8;

{       IF typname='A --->' THEN typ:=9;
				IF typname='---> A' THEN typ:=10;
				IF typname='B --->' THEN typ:=11;
				IF typname='---> B' THEN typ:=12;
				IF typname='C --->' THEN typ:=13;
				IF typname='---> C' THEN typ:=14;}

        { Festlegung der Farben: }
        temp := COPY(line, 5 * entry + 1,entry);
        temp := trim(temp);
        if temp <> '' then zfarbe := vali(temp)
        else
        begin
          temp := COPY(line, 3 * entry + 1,entry);
          temp := trim(temp);
          farbname := big(temp);
          zfarbe := 1;

          if (farbname = 'BLACK') or (farbname = 'SCHWARZ') or (farbname = 'NOIR') then zfarbe := rgb(0,0,0);
          if (farbname = 'RED') or (farbname = 'ROT') or (farbname = 'ROUGE') then zfarbe := rgb(255,0,0);
          if (farbname = 'GREEN') or (farbname = 'GR¸N') or (farbname = 'VERT') then zfarbe := rgb(0,127,0);
          if (farbname = 'BLUE') or (farbname = 'BLAU') or (farbname = 'BLEU') then zfarbe := rgb(0,0,255);
          if (farbname = 'YELLOW') or (farbname = 'GELB') or (farbname = 'JAUNE') then zfarbe := rgb(255,255,0);
          if (farbname = 'VIOLET') or (farbname = 'VIOLETT') or (farbname = 'VIOLET') then zfarbe := rgb(255,0,255);
          if (farbname = 'TURQUOISE') or (farbname = 'T¸RKIS') or (farbname = 'TURQUOIS') then zfarbe := rgb(0,127,127);
          if (farbname = 'WHITE') or (farbname = 'WEIﬂ') or (farbname = 'BLANC') then zfarbe := rgb(255,255,255);
        end;

        temp := COPY(line, 4 * entry + 1,entry);
        temp := trim(temp);
        val(temp, afarbe, err);
        if afarbe = 0 then afarbe := 1;

        StrPCopy(str, xbez + ' -> ' + ybez);
        {%PK auskommentiert IF status THEN}
        begin
          temp2 := xname;
          temp3 := yname;
          if (not loaddata(xbez, xachse, temp2, xmin, xmax)) or
            (not loaddata(ybez, yachse, temp3, ymin, ymax)) then status := False;
          xname := temp2;
          yname := temp3;
        end;
      end;
    end;
    closefile(Source);



    for err := c + 1 to max do graf_data[err].status := False;

    {&&: 'maxvar:=0' entfernt}
{Es wird stets eine Kopie der Variablendaten geladen,
		um ƒnderungen der Bereichsgrenzen erst nach erneutem Programmablauf
		wirksam werden zu lassen
						 ƒnderung 3.3.93 von H.Reichelt/C.Nieke }

    assignfile(Source, range_wrkfilekop);
    {$I-} reset(Source);{$I+}
    if ioresult = 0 then
    begin
      maxvar := 0;
      readln(Source, line);
      while not EOF(Source) do
      begin
        INC(maxvar);
        readln(Source, line);
      end;
      closefile(Source);
    end;
  end 
  else
  begin
    for err := 1 to max do with graf_data[err] do
      begin
        xachse := 0;
        yachse := 0;
        xmin := -1;
        ymin := -1;
        xmax := 1;
        ymax := 1;
        xname := '';
        yname := '';
			end;
  end;
end;


procedure Grafenfenster.GetMaxVar;{%B6 Neue Procedure}
var 
  Source: textfile;
  line: shortstring;
begin
  assignfile(Source, range_wrkfile);
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then
  begin
    maxvar := 0;
    readln(Source, line);
    while not EOF(Source) do
    begin
      INC(maxvar);
      readln(Source, line);
    end;
    closefile(Source);
  end;
end;


function grafenfenster.Nullpunkt_X(G: Grafen): Integer;
var 
	d, St: Real48;
begin
  with G do 
  begin
    d := xmax - xmin;
    {%PK 30 Absturzsicherung}
    if d = 0 then d := 100;
    St := (WinWidth - 2 * rand + 1) / d;
    nullpunkt_X := truncieren(rand - (xmin * St))
  end;
end;

function grafenfenster.Nullpunkt_Y(G: Grafen): Integer;
var 
  d, St: Real48;
begin
  with G do 
  begin
    d := ymax - ymin;
    {%PK 30 Absturzsicherung}
    if d = 0 then d := 100;
    St := (WinHeight - 2 * rand) / d;
    Nullpunkt_Y := truncieren(WinHeight - rand + (ymin * St));
  end;
end;

function grafenfenster.xk(nr: Byte; xr: Real48): Integer;
begin
	with graf_data[nr] do xk := truncieren(xnull + xr * fx);
end;

function grafenfenster.yk(nr: Byte; yr: Real48): Integer;
begin
  with graf_data[nr] do yk := truncieren(ynull - yr * fy);
end;

procedure grafenfenster.punkt(DC: HDC; n: Word; x, y: Integer);
begin
  SetPixel(DC, x, y, graf_data[n].zfarbe);
end;

procedure grafenfenster.kreuz(DC: HDC; n: Word; x, y: Integer);
begin
  MoveTo(DC, x, y - breite);
  LineTo(DC, x, y + breite);
  MoveTo(DC, x - breite, y);
  LineTo(DC, x + breite, y);
end;

procedure grafenfenster.kreis(DC: HDC; n: Word; x, y: Integer);
begin
  Ellipse(DC, x - breite DIV 2, y - breite DIV 2, x + breite DIV 2, y + breite div 2);
end;

procedure grafenfenster.dreieck(DC: HDC; n: Word; x, y: Integer);
begin
	MoveTo(DC, x, y);
  LineTo(DC, x + 2 * breite, y);
  LineTo(DC, x + breite, y - breite);
  LineTo(DC, x, y);
end;

procedure grafenfenster.rechteck(DC: HDC; n: Word; x, y: Integer);
begin
  MoveTo(DC, x - breite DIV 2, y - breite div 2);
  LineTo(DC, x - breite DIV 2, y + breite div 2);
  LineTo(DC, x + breite DIV 2, y + breite div 2);
  LineTo(DC, x + breite DIV 2, y - breite div 2);
  LineTo(DC, x - breite DIV 2, y - breite div 2);
end;

procedure grafenfenster.stab(DC: HDC; n: Word; x, y: Integer);
begin
  MoveTo(DC, x, startpos.y + nullpunkt_y(graf_data[n]));
	LineTo(DC, x, y);
end;

procedure grafenfenster.update_chart(DC: HDC; first_to_draw: Boolean);
var 
  yd: Real48;
  c, c2, k, zaehler: Integer;{&CK14a: weitere Variablen}
  nr: Word;
  thepen, oldpen: hpen;
  values: file;
begin
	if not (aendern_gr or pakmaform.global_zwischenspeichern) or pakmaform.mgraphendatenimmerzeichnen.Checked or Force_Update_Chart then
  begin
    for c := 1 to 3 do
    begin
      Startpunkt_ok[c] := False;
      Endpunkt_ok[c] := False;
    end;
    assignfile(Values, valuefile);
    {$I-} reset(values, 6);{$I+}
    First := True;
		if ioresult = 0 then
    begin
      while not EOF(values) do
      begin
        {$I-} blockread(values, varvalue, anz_aus + 1);{$I+} {&CK18b:anz_aus}
        if ioresult = 0 then if varvalue[0] = id_neugraf then First := True 
          else {&CK20a:neue Zeile}
          if varvalue[0] = id_cleargraf{&CK14b: THEN-Teil neu eingefÅhrt} then 
          begin
            thepen := createpen(ps_solid, 1,f_weiss);
            oldpen := SelectObject(DC, thepen);
            k := 1;
            for c2 := max downto 1 do if graf_data[c2].status then k := c2;

            if not pakmaform.global_zwischenspeichern then {&SB35: neu}

							with graf_data[k] do
							begin
								rectangle(DC, startpos.x, startpos.y, startpos.x + xursprung - 1,startpos.y + yursprung - 1);
                rectangle(DC, startpos.x + xursprung + 1,startpos.y, endpos.x, startpos.y + yursprung - 1);
                rectangle(DC, startpos.x, startpos.y + yursprung + 1,startpos.x + xursprung - 1,endpos.y);
                rectangle(DC, startpos.x + xursprung + 1,startpos.y + yursprung + 1,endpos.x, endpos.y);
              end;
            SelectObject(DC, oldpen);
            DeleteObject(thepen);
            draw_koordinatensystem(DC);
            First := True;
          end
          {&CK< -}
          else 
          begin
            for nr := 1 to max do {%PK auskommentiert} with graf_data[nr] do if status then
                begin
                  if not first_to_draw then for c := 1 to 5 do if darstellung[c] then
                      {&SB31: ge‰ndert}

                      begin
                        case c of
                          1: yd := varvalue[yachse];
                          2: if (not First) and (x_ <> varvalue[xachse]) then yd := (y_ - varvalue[yachse]) / (x_ - varvalue[xachse])
                            else yd := 0;
                          3: yd := varvalue[yachse];
                          4: if not First then yd := yd_[c] + ((varvalue[xachse] - x_) * varvalue[yachse])
                            else yd := 0;
                          5: yd := varvalue[yachse];
												end;
                        if First then MoveTo(DC, startpos.x + xk(nr, varvalue[xachse]), startpos.y + yk(nr, yd));
                        if first_to_draw then
                        begin
                          xrmin := varvalue[xachse];
                          xrmax := xrmin;
                          yrmin := yd;
                          yrmax := yd;
                          first_to_draw := False;
                        end 
                        else
                        begin
                          if varvalue[xachse] > xrmax then xrmax := varvalue[xachse];
                          if varvalue[xachse] < xrmin then xrmin := varvalue[xachse];
                          if yd > yrmax then yrmax := yd;
                          if yd < yrmin then yrmin := yd;
                        end;
{%PK neu eingef¸hrt um Berechnungenn auszuf¸hren, aber Graph nicht zu zeichnen
auskommentiert  ist ¸berfˆ¸ssig, wenn weiter oben gleiche Abfrage aktiv IF graf_data[nr].status THEN}
                        {  begin {%PK}
                        thepen := createpen(ps_solid, 1,zfarbe);
                        oldpen := SelectObject(DC, thepen);

                        case typ of
                          1: punkt(DC, nr, startpos.x + xk(nr, varvalue[xachse]), startpos.y + yk(nr, yd));
                          2: kreuz(DC, nr, startpos.x + xk(nr, varvalue[xachse]), startpos.y + yk(nr, yd));
                          3: stab(DC, nr, startpos.x + xk(nr, varvalue[xachse]), startpos.y + yk(nr, yd));
                          4: kreis(DC, nr, startpos.x + xk(nr, varvalue[xachse]), startpos.y + yk(nr, yd));
													5: rechteck(DC, nr, startpos.x + xk(nr, varvalue[xachse]), startpos.y + yk(nr, yd));
                          6: dreieck(DC, nr, startpos.x + xk(nr, varvalue[xachse]), startpos.y + yk(nr, yd));
                          7: if not First then 
                            begin
                              MoveTo(DC, startpos.x + xk(nr, x_), startpos.y + yk(nr, yd_[c]));
                              LineTo(DC, startpos.x + xk(nr, varvalue[xachse]), startpos.y + yk(nr, yd));
                            end;
                          8: if not First then 
                            begin
                              MoveTo(DC, startpos.x + xk(nr, x_), startpos.y + yk(nr, yd_[c]));
                              LineTo(DC, startpos.x + xk(nr, varvalue[xachse]), startpos.y + yk(nr, yd));
                              kreis(DC, nr, startpos.x + xk(nr, varvalue[xachse]), startpos.y + yk(nr, yd));
                            end;
                          9:
                          begin
                            startpunkt_x[1] := varvalue[xachse];
                            startpunkt_y[1] := varvalue[yachse];
                            startpunkt_ok[1] := True;
                            if endpunkt_ok[1] then
                            begin
                              MoveTo(DC, startpos.x + xk(nr, startpunkt_x[1]), startpos.y + yk(nr, startpunkt_y[1]));
                              LineTo(DC, startpos.x + xk(nr, endpunkt_x[1]), startpos.y + yk(nr, endpunkt_y[1]));
                              endpunkt_ok[1] := False;
                              startpunkt_ok[1] := False;
                            end;
                          end;
                          10:
                          begin
														endpunkt_x[1] := varvalue[xachse];
                            endpunkt_y[1] := varvalue[yachse];
                            endpunkt_ok[1] := True;
                            if startpunkt_ok[1] then
                            begin
                              MoveTo(DC, startpos.x + xk(nr, startpunkt_x[1]), startpos.y + yk(nr, startpunkt_y[1]));
                              LineTo(DC, startpos.x + xk(nr, endpunkt_x[1]), startpos.y + yk(nr, endpunkt_y[1]));
                              endpunkt_ok[1] := False;
                              startpunkt_ok[1] := False;
                            end;
                          end;
                          11:
                          begin
                            startpunkt_x[2] := varvalue[xachse];
                            startpunkt_y[2] := varvalue[yachse];
                            startpunkt_ok[2] := True;
                            if endpunkt_ok[2] then
                            begin
                              MoveTo(DC, startpos.x + xk(nr, startpunkt_x[2]), startpos.y + yk(nr, startpunkt_y[2]));
                              LineTo(DC, startpos.x + xk(nr, endpunkt_x[2]), startpos.y + yk(nr, endpunkt_y[2]));
                              endpunkt_ok[2] := False;
                              startpunkt_ok[2] := False;
                            end;
                          end;
                          12:
                          begin
                            endpunkt_x[2] := varvalue[xachse];
                            endpunkt_y[2] := varvalue[yachse];
														endpunkt_ok[2] := True;
                            if startpunkt_ok[2] then
                            begin
                              MoveTo(DC, startpos.x + xk(nr, startpunkt_x[2]), startpos.y + yk(nr, startpunkt_y[2]));
                              LineTo(DC, startpos.x + xk(nr, endpunkt_x[2]), startpos.y + yk(nr, endpunkt_y[2]));
                              endpunkt_ok[2] := False;
                              startpunkt_ok[2] := False;
                            end;
                          end;
                          13:
                          begin
                            startpunkt_x[3] := varvalue[xachse];
                            startpunkt_y[3] := varvalue[yachse];
                            startpunkt_ok[3] := True;
                            if endpunkt_ok[3] then
                            begin
                              MoveTo(DC, startpos.x + xk(nr, startpunkt_x[3]), startpos.y + yk(nr, startpunkt_y[3]));
                              LineTo(DC, startpos.x + xk(nr, endpunkt_x[3]), startpos.y + yk(nr, endpunkt_y[3]));
                              endpunkt_ok[3] := False;
                              startpunkt_ok[3] := False;
                            end;
                          end;
                          14:
                          begin
                            endpunkt_x[3] := varvalue[xachse];
                            endpunkt_y[3] := varvalue[yachse];
                            endpunkt_ok[3] := True;
                            if startpunkt_ok[3] then
														begin
                              MoveTo(DC, startpos.x + xk(nr, startpunkt_x[3]), startpos.y + yk(nr, startpunkt_y[3]));
                              LineTo(DC, startpos.x + xk(nr, endpunkt_x[3]), startpos.y + yk(nr, endpunkt_y[3]));
                              endpunkt_ok[3] := False;
                              startpunkt_ok[3] := False;
                            end;
                          end;
                        end;{case}
                        SelectObject(DC, oldpen);
                        DeleteObject(thepen);

                        {  end;{%PK}

                        yd_[c] := yd;
                      end;{if Darstellung}
                  x_ := varvalue[xachse];
                  y_ := varvalue[yachse];
                end;{if status}
            First := False;
          end;{if cleargraph}
      end;{while not eof}
      closefile(values);
    end;{if ioresult=0}
  end;
end;{proc}

procedure grafenfenster.Zeichne_animation(DC: HDC);
var 
	c, d: Integer;
  yd: Real48;
  ps: TPaintStruct;
  thepen, oldpen: hpen;
begin
	if varvalue[0] = id_neugraf then First := True
  else {&CK20b:neue Zeile}
  if varvalue[0] = id_cleargraf{&CK14c: THEN-Teil neu eingefÅhrt} then
  begin
    thepen := createpen(ps_solid, 1,f_weiss);
    oldpen := SelectObject(DC, thepen);
    d := 1;
    for c := max downto 1 do if graf_data[c].status then d := c;
    with graf_data[d] do
(*    begin{&SB5: ge‰ndert}
				 rectangle(DC,startpos.x            ,startpos.y            ,startpos.x+xursprung-1,startpos.y+yursprung-1);
				 rectangle(DC,startpos.x+xursprung+1,startpos.y            ,endpos.x              ,startpos.y+yursprung-1);
				 rectangle(DC,startpos.x            ,startpos.y+yursprung+1,startpos.x+xursprung-1,endpos.y);
				 rectangle(DC,startpos.x+xursprung+1,startpos.y+yursprung+1,endpos.x              ,endpos.y);
    end;*)
    SelectObject(DC, oldpen);
    DeleteObject(thepen);
    draw_koordinatensystem(DC);
    First := True;
  end
  else 
  begin
    if draw[0] then for c := 1 to max do with graf_data[c] do if status then
					begin
            for d := 1 to 5 do if darstellung[d] then
              begin
                case d of
                  1: yd := varvalue[yachse];
									2: if (not First) and (x_ <> varvalue[xachse]) then yd := (y_ - varvalue[yachse]) / (x_ - varvalue[xachse])
                    else yd := 0;
                  3: yd := varvalue[yachse];
                  4: if not First then yd := yd_[d] + ((varvalue[xachse] - x_) * varvalue[yachse])
                    else yd := 0;
                  5: yd := varvalue[yachse];
                end;
                if First then
                begin
                  xrmin := varvalue[xachse];
                  xrmax := xrmin;
                  yrmin := yd;
                  yrmax := yd;
                end
                else
                begin
                  if varvalue[xachse] > xrmax then xrmax := varvalue[xachse];
                  if varvalue[xachse] < xrmin then xrmin := varvalue[xachse];
                  if yd > yrmax then yrmax := yd;
                  if yd < yrmin then yrmin := yd;
                end;

                thepen := createpen(ps_solid, 1,zfarbe);
								oldpen := SelectObject(DC, thepen);
                case typ of
                  1: punkt(DC, c, startpos.x + xk(c, varvalue[xachse]), startpos.y + yk(c, yd));
                  2: kreuz(DC, c, startpos.x + xk(c, varvalue[xachse]), startpos.y + yk(c, yd));
                  3: stab(DC, c, startpos.x + xk(c, varvalue[xachse]), startpos.y + yk(c, yd));
									4: kreis(DC, c, startpos.x + xk(c, varvalue[xachse]), startpos.y + yk(c, yd));
                  5: rechteck(DC, c, startpos.x + xk(c, varvalue[xachse]), startpos.y + yk(c, yd));
                  6: dreieck(DC, c, startpos.x + xk(c, varvalue[xachse]), startpos.y + yk(c, yd));
                  7: if not First then
                    begin
                      MoveToex(DC, startpos.x + xk(c, x_), startpos.y + yk(c, yd_[d]), NIL);
                      LineTo(DC, startpos.x + xk(c, varvalue[xachse]), startpos.y + yk(c, yd));
                    end;{ELSE kreis(DC, c,startpos.x+ xk(c,varvalue[xachse]),startpos.y + yk(c,yd));}
                  8: if not First then
                    begin
                      MoveToex(DC, startpos.x + xk(c, x_), startpos.y + yk(c, yd_[d]), NIL);
                      LineTo(DC, startpos.x + xk(c, varvalue[xachse]), startpos.y + yk(c, yd));
                      kreis(DC, c, startpos.x + xk(c, varvalue[xachse]), startpos.y + yk(c, yd));
                    end 
                    else kreis(DC, c, startpos.x + xk(c, varvalue[xachse]), startpos.y + yk(c, yd));
                  9:
                  begin
                    startpunkt_x[1] := varvalue[xachse];
                    startpunkt_y[1] := varvalue[yachse];
                    startpunkt_ok[1] := True;
                    if endpunkt_ok[1] then
                    begin
                      MoveToex(DC, startpos.x + xk(c, startpunkt_x[1]), startpos.y + yk(c, startpunkt_y[1]), NIL);
											LineTo(DC, startpos.x + xk(c, endpunkt_x[1]), startpos.y + yk(c, endpunkt_y[1]));
                      endpunkt_ok[1] := False;
                      startpunkt_ok[1] := False;
                    end;
                  end;
									10:
                  begin
                    endpunkt_x[1] := varvalue[xachse];
                    endpunkt_y[1] := varvalue[yachse];
                    endpunkt_ok[1] := True;
                    if startpunkt_ok[1] then
                    begin
                      MoveToex(DC, startpos.x + xk(c, startpunkt_x[1]), startpos.y + yk(c, startpunkt_y[1]), NIL);
                      LineTo(DC, startpos.x + xk(c, endpunkt_x[1]), startpos.y + yk(c, endpunkt_y[1]));
                      endpunkt_ok[1] := False;
                      startpunkt_ok[1] := False;
                    end;
                  end;
                  11:
                  begin
                    startpunkt_x[2] := varvalue[xachse];
                    startpunkt_y[2] := varvalue[yachse];
                    startpunkt_ok[2] := True;
                    if endpunkt_ok[2] then
                    begin
                      MoveToex(DC, startpos.x + xk(c, startpunkt_x[2]), startpos.y + yk(c, startpunkt_y[2]), NIL);
                      LineTo(DC, startpos.x + xk(c, endpunkt_x[2]), startpos.y + yk(c, endpunkt_y[2]));
                      endpunkt_ok[2] := False;
											startpunkt_ok[2] := False;
                    end;
                  end;
                  12:
                  begin
										endpunkt_x[2] := varvalue[xachse];
                    endpunkt_y[2] := varvalue[yachse];
                    endpunkt_ok[2] := True;
                    if startpunkt_ok[2] then
                    begin
                      MoveToex(DC, startpos.x + xk(c, startpunkt_x[2]), startpos.y + yk(c, startpunkt_y[2]), NIL);
                      LineTo(DC, startpos.x + xk(c, endpunkt_x[2]), startpos.y + yk(c, endpunkt_y[2]));
                      endpunkt_ok[2] := False;
                      startpunkt_ok[2] := False;
                    end;
                  end;
                  13:
                  begin
                    startpunkt_x[3] := varvalue[xachse];
                    startpunkt_y[3] := varvalue[yachse];
                    startpunkt_ok[3] := True;
                    if endpunkt_ok[3] then
                    begin
                      MoveToex(DC, startpos.x + xk(c, startpunkt_x[3]), startpos.y + yk(c, startpunkt_y[3]), NIL);
                      LineTo(DC, startpos.x + xk(c, endpunkt_x[3]), startpos.y + yk(c, endpunkt_y[3]));
                      endpunkt_ok[3] := False;
                      startpunkt_ok[3] := False;
                    end;
									end;
                  14:
                  begin
                    endpunkt_x[3] := varvalue[xachse];
                    endpunkt_y[3] := varvalue[yachse];

										endpunkt_ok[3] := True;
                    if startpunkt_ok[3] then
                    begin
                      MoveToex(DC, startpos.x + xk(c, startpunkt_x[3]), startpos.y + yk(c, startpunkt_y[3]), NIL);
                      LineTo(DC, startpos.x + xk(c, endpunkt_x[3]), startpos.y + yk(c, endpunkt_y[3]));
                      endpunkt_ok[3] := False;
                      startpunkt_ok[3] := False;
                    end;
                  end;
                end;{Case}
                SelectObject(DC, oldpen);
                DeleteObject(thepen);
                yd_[d] := yd;
              end;{IF Darstellung...}
            x_ := varvalue[xachse];
            y_ := varvalue[yachse];
          end;{IF Status}
    First := False;
  end;{IF Cleargraph}
end;{&CK14d:zugehîriges END}


procedure CheckMaxMin(var min, max: Real48);{&&:neue Prozedur}

var 
  k2, maxj, minj: Integer;
  maxd: Real48;
  minr, maxr: Real48;{ %B1 von double auf real48 ge‰ndert}
begin
  minr := min;
  maxr := max;

{ maxd := Abs((Max-Min)*0.75);
  if maxd > 3 then minr:=round(minr);
  if maxd > 3 then maxr:=round(maxr); }
  k2 := 5;
  {%PK Absturzsicherung}

  if maxr = 0 then
  {&SB93: ge‰ndert}
  begin
    maxr := 1;
    if abs(minr / maxr) < 0.1 then minr := 0;
    maxr := 0;
  end
  else if abs(minr / maxr) < 0.1 then minr := 0;

  if minr = 0 then
  {&SB93: neu}
  begin
		minr := 1;
    if abs(maxr / minr) < 0.1 then maxr := 0;
    minr := 0;
  end
  else if abs(maxr / minr) < 0.1 then maxr := 0;

  if (maxr = abs(minr)) or (minr = 0) then k2 := 10;

  maxj := 0;
  minj := 0;

  if abs(maxr) >= 100 then
  begin
    repeat
      maxr := round(round(maxr) / 10) * 10;
      inc(maxj);
      maxr := maxr / 10;
    until abs(maxr) < 100;
  end;
  if (abs(maxr) < 0.01) and (maxr <> 0) then
  begin
    repeat
      dec(maxj);
      maxr := maxr * 10;
    until abs(maxr) >= 10;
  end;

  minj := 0;
	if abs(minr) >= 100 then
  begin
    repeat
      inc(minj);
      minr := minr / 10;
    until abs(minr) < 100;{%B8}
  end;

  if (abs(minr) < 0.01) and (minr <> 0) then
  begin
    repeat
      dec(minj);
      minr := minr * 10;
    until abs(minr) >= 10;
  end;

  if (abs(maxr) >= 50) then maxr := trunc(trunc(maxr) / 5) * 5
  else if (abs(maxr) >= k2) then maxr := trunc(trunc(maxr) / 2) * 2
  else if (abs(maxr) >= 1.5) then maxr := trunc(maxr * 10) / 10
  else if (abs(maxr) > 1) then maxr := round(maxr);
  {   else if (abs(maxr) > 0.01) then maxr:=round(maxr); }

  if (abs(minr) >= 50) then minr := trunc(trunc(minr) / 5) * 5
  else if (abs(minr) >= k2) then minr := trunc(trunc(minr) / 2) * 2
  else if (abs(minr) >= 1.5) then minr := trunc(minr * 10) / 10
  else if (abs(minr) > 1) then minr := round(minr);
  { else if(abs(minr) > 1) then minr:=round(minr);}

	if maxj <> 0 then maxr := maxr * exp((maxj) * ln(10.0));
  if minj <> 0 then minr := minr * exp((minj) * ln(10.0));

  if minr = maxr then
  {&SB58c: neu}
  begin
    if trunc(min) <> round(max) then
    begin
      min := trunc(min);
      max := round(max);
    end;
  end
  else
  begin
    min := minr;
    max := maxr;
  end;
end;

procedure grafenfenster.CheckGrenzen(var min, max: Real48);
var 
  dmax, dmin, nmin, nmax, maxd: Extended;
  c, k2: Integer;
  {%B1 k2 und die n‰chsten 3 Zeile sind nur f¸r Testzwecke}
  teststr: array[0..14] of Char;
  te1, te2: String[100];
  txmi, txma: array[0..6] of Char;
const 
	ZExp: array[0..9] of Real48 = (1,10,1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9);
{ Function ZExp(n : Integer) : Integer ;
  Begin
    IF n=0 THEN ZExp:=1
		 ELSE ZExp:=10*ZExp(n-1);
  End;  } {&CK16: Bemerkung: Rekursion ist hier doch wohl total unnîtig.
                  öbrigens reicht Integer nicht fÅr n=0..9. Ist auch nicht
                  sinnvoll, weil ZExp sowieso als real48 benîtigt wird!}
begin
  maxd := Abs((Max - Min) * 0.75);
  C := 0;

{str(min:6:2,te1);
  str(max:6:2,te2);
  strpcopy(teststr,te1+te2);
	messagedlg(HElement, teststr, 'TestMessagedlg', mb_ok);}

  repeat
    Inc(C);
    nmin := truncieren(Min * ZExp[C]) / ZExp[C];
    nmax := truncieren(Max * ZExp[C]) / ZExp[C];
    dmax := abs(NMax - Max);
    dmin := abs(NMin - Min);
  until ((dmax <= maxd) and (dmin <= maxd)) or (C > 8);
  C := 0;
  repeat
    Inc(C);
  until (Abs(Frac(nMax * ZExp[C])) < 1E-8) or (frac(nmax * zexp[c]) = -1) or (C > 8);
	while NMax < Max do NMax := ((NMax * ZExp[c]) + 1) / ZExp[c];

  C := 0;
  repeat
    Inc(C);
  until (Abs(Frac(nMin * ZExp[C])) < 1E-8) or (frac(nmin * zexp[c]) = -1) or (C > 8);


  while NMin > Min do NMin := ((NMin * ZExp[c]) - 1) / ZExp[c];
  max := nmax;
  min := nmin;
end;

{&&:erhebliche énderungen}
procedure grafenfenster.draw_koordinatensystem(PaintDC: HDC);
const MINIMUM_YURSPRUNG = 50;
var
	c, c2, x, y, ident, k, ll, jlen, CAchs, IdAchs, BezCount, ny: Integer;
	AchsAb1, AchsAb2, c3: Integer;
	jj, ii: Real48;
	textcons, textcon: Real48;
	xb, yb, color, jjstring: String;
  thepen, oldpen: hpen;
  taconst: Word;
  mylogfont: TLogFont;
  iden: array[0..max] of Integer;
  zehpot: array[0..max] of Real48;
  abstand_von_rechter_yachse: Integer;
  procedure MyTextOut(DC: HDC; x, y: Integer; s: shortstring; l: Integer);
	var
    c, e: Integer;
    r: Longint;
    nstr: array[0..100] of Char;
    ss: shortstring;
	begin
		c := 1;
		repeat
      ss := '';
      while (s[c] <> '{') and (c <= l) do
      begin
        ss := ss + s[c];
        INC(c);
      end;
      if length(ss) > 0 then
      begin
        {&&:neu} ss := trim(ss);
        StrPCopy(nstr, ss);
        TextOut(DC, x, y, nstr, Length(ss));
        y := y + Hoehe_Bemassung * 2;
      end;
      if (c < l) and (s[c] = '{') then
      {&CK17:Zusatzabfrage c<l}
      begin
        ss := '';
        while s[c] <> '}' do
        begin
          INC(c);
					ss := ss + s[c];
        end;
        ss[length(ss)] := ' ';
        ss := trim(ss);
        val(ss, r, e);
        SetTextColor(DC, r);
        INC(c);
			end;
    until c > l;
  end;
  {&&:erheblich verÑndert}
  procedure bemassung(DC: HDC; n: Word; x, y, k: Integer; var jj, ii: Real48; taconst: Word);
  var
    Count, textcons: Integer;
    bem: shortstring;
    c, diff: Real48;
    xmin_bemass, ymin_bemass, xmax_bemass, ymax_bemass: Real48;
    bemass1_hlp, bemass2_hlp: Real48;
    anz, kanz, maxanz: Integer;
    bemstr: array[0..8] of Char;
		taconst1: Word;
		textgroesse: tSize;
	begin
    with graf_data[n] do

    begin{Bemassung}

      xmin_bemass := xmin;
      ymin_bemass := ymin;
			xmax_bemass := xmax;
      ymax_bemass := ymax;

      CheckMaxMin(xmin_bemass, xmax_bemass);
      CheckMaxMin(ymin_bemass, ymax_bemass);

      SetTextColor(DC, graf_data[n].zfarbe);
      {X-Achse Bemassung beginnen}
      if n = k then
      begin
        maxanz := truncieren((WinWidth - 2 * rand) / (breite_bemassung / 2));
        diff := Abs(xmax_bemass - xmin_bemass);
				ii := 1;
				if diff = 0 then diff := 1 else
				begin
					if diff > 1000 then
					begin
						repeat
							diff := diff / 10;
							ii := ii * 10;
						until diff <= 100;
						diff := round(diff);
					end;
					if diff < 0.1 then
					begin
						repeat
							diff := diff * 10;
							ii := ii / 10;
						until diff >= 10;
						diff := round(diff);
					end;
				end;
				anz := 100;
				kanz := 100;
				if diff >= 1 then kanz := 10;
				if diff > 5 then kanz := 1;

        bemass1_hlp := 0;
        bemass2_hlp := 0;
        repeat
					if anz > 1 then DEC(anz);
          bemass1_hlp := truncieren(kanz * diff / anz);
          bemass2_hlp := (diff / anz) * kanz;
        until (anz < maxanz) and (abs(bemass1_hlp - bemass2_hlp) < 1e-2) or (anz = 1);
        if WinWidth >= 150 then
        if (xmin_bemass >= 0) or (xmax_bemass <= 0) then
        begin
  	      Anz := Maximum(4, anz);
				end
				else
				begin
					if Anz > 2 then Anz := Maximum(4, Anz) else Anz := 2;
				end;
				Anz := Minimum(10, Anz);

				if xmin_bemass < xmax_bemass then c := xmin_bemass / ii
				else c := xmax_bemass / ii;
				repeat
					Str(C: 5: 2, bem);
					while (((bem[length(bem)] = '0') and (pos('.', bem) > 0)) or (bem[length(bem)] = '.')) do bem := COPY(bem, 1,length(bem) - 1);
					StrPCopy(bemstr, bem);
					if y < WinHeight div 2 then
					begin
						SetTextAlign(DC, ta_Center + ta_Top);
						gettextextentpoint32(dc, bemstr, strlen(bemstr), textgroesse);{&SB2: neu}
						if (xk(n, c * ii) - textgroesse.cx  div 2 >= - 5) and (startpos.x + xk(n, c * ii) + textgroesse.cx div 2 <= endpos.x + 5) then
							TextOut(DC, startpos.x + xk(n, c * ii), startpos.y + truncieren(y + 1.5 * breite), bemstr, length(bem));
					end
					else
					begin
						SetTextAlign(DC, ta_Center + ta_Bottom);
						gettextextentpoint32(dc, bemstr, strlen(bemstr), textgroesse);{&SB2: neu}
						if (xk(n, c * ii) - textgroesse.cx  div 2 >= - 5) and (startpos.x + xk(n, c * ii) + textgroesse.cx div 2 <= endpos.x + 5) then
							TextOut(DC, startpos.x + xk(n, c * ii), startpos.y + truncieren(y + 5 * breite), bemstr, length(bem));
					end;
					MoveTO(DC, startpos.x + xk(n, c * ii), startpos.y + y - breite);
					LineTO(DC, startpos.x + xk(n, c * ii), startpos.y + y + breite);
					c := c + (diff / anz);

				until (c > xmax_bemass / ii + 0.009) and (c > xmin_bemass / ii + 0.009);
			end;

			{Bemassung der Y-Achse beginnen}

			maxanz := truncieren((WinHeight - 2 * rand) / (hoehe_bemassung * 2)); //war 1,5 !Graph!
			diff := Abs(ymax_bemass - ymin_bemass);
			jj := 1;
			if diff = 0 then diff := 1
			else
			begin
				if diff > 1000 then
				begin
					repeat
						diff := diff / 10;
						jj := jj * 10;

					until diff <= 100;
					diff := round(diff);
				end;
				if diff < 0.025 then
				begin
					repeat
						diff := diff * 10;
						jj := jj / 10;

					until diff >= 10;
					diff := round(diff);
				end;
			end;
			anz := 50;
			kanz := 100;
			if diff >= 1 then kanz := 10;
			if diff > 5 then kanz := 1;

			bemass1_hlp := 0;
			bemass2_hlp := 0;
			repeat
				if anz > 1 then DEC(anz);
				bemass1_hlp := truncieren(kanz * diff / anz);
				bemass2_hlp := (diff / anz) * kanz;
			until (anz < maxanz) and (abs(bemass1_hlp - bemass2_hlp) < 1e-2) or (anz = 1);
			if WinHeight >= 100 then
			if (ymin_bemass >= 0) or (ymax_bemass <= 0) then
			begin
				Anz := Maximum(4, anz);
			end
			else
			begin
				if Anz > 2 then Anz := Maximum(4, Anz) else Anz := 2;
			end;
			Anz := Minimum(10, Anz);

			if ymin_bemass < ymax_bemass then c := ymin_bemass / jj
			else c := ymax_bemass / jj;


			repeat
				Str(C: 5: 2, bem);
				while (((bem[length(bem)] = '0') and (pos('.', bem) > 0)) or (bem[length(bem)] = '.')) do bem := COPY(bem, 1,length(bem) - 1);
				StrPCopy(bemstr, bem);
				if x < WinWidth div 2 then
				begin
					if taconst = ta_right then textcons := 1
					else textcons := -5;
					if taconst = ta_right then taconst1 := ta_left
					else taconst1 := ta_right;
					SetTextAlign(DC, taconst1);

					if yk(n, c * jj) - hoehe_bemassung div 2 <= winheight - rand then
					begin
						TextOut(DC, startpos.x + x + truncieren(1.5 * breite) + textcons * 3, startpos.y + yk(n, c * jj) - hoehe_bemassung DIV 2,	bemstr, length(bem));
						if taconst = ta_left then
						begin
							{nur obere bzw. untere Teilstriche zeichnen  ƒnderung C.Nieke 17.3.94 }
							MoveTO(DC, startpos.x + x - breite, startpos.y + yk(n, c * jj));
							LineTO(DC, startpos.x + x(*+breite*), startpos.y + yk(n, c * jj));
						end
						else
						begin
							MoveTO(DC, startpos.x + x(*-breite*), startpos.y + yk(n, c * jj));
							LineTO(DC, startpos.x + x + breite, startpos.y + yk(n, c * jj));
						end;
					end;
				end
				else
				begin
					if taconst = ta_left then taconst1 := ta_right
					else taconst1 := ta_left;
					if taconst1 = ta_left then textcons := 5
					else textcons := -1;

					SetTextAlign(DC, taconst1);
					if yk(n, c * jj) - hoehe_bemassung div 2 <= winheight - rand then
					begin
						TextOut(DC, startpos.x + x - truncieren(1.5 * breite) + textcons * 3, startpos.y + yk(n, c * jj) - hoehe_bemassung DIV 2,	bemstr, length(bem));
						if taconst1 = ta_right then
						begin
							MoveTO(DC, startpos.x + x - breite, startpos.y + yk(n, c * jj));
							LineTO(DC, startpos.x + x(*+breite*), startpos.y + yk(n, c * jj));
						end
						else
						begin
							MoveTO(DC, startpos.x + x(*-breite*), startpos.y + yk(n, c * jj));
							LineTO(DC, startpos.x + x + breite, startpos.y + yk(n, c * jj));
						end;
					end;
				end;

				c := c + (diff / anz);

			until (c > ymax_bemass / jj + 0.001) and (c > ymin_bemass / jj + 0.001);
		end;
	end;{Bemassung}
begin{Draw_Koordinatensystem}

{ in dieser Procedure muessen alle .xbez-Felder in .xname und alle
		.ybez-Felder in .yname umbenannt, und ausserdem 5 Zeilen Code
		eingefuegt werden }

  {&&}{ k: 1. aktive x-Achse   ƒnderung C.Nieke 17.3.94  }

  for c2 := max downto 1 do if graf_data[c2].status then k := c2;

  SelectObject(PaintDC, Thefont);

  {iden[c]=1, wenn Grafenbeschriftung mit einer vorherigen zusammenf‰llt  ƒnderung C.Nieke 17.3.94 }


	CAchs := 0;{Z‰hlt die wirklich zu zeichnenden Achsen} {&&:neu}
  IdAchs := 0;{Z‰hlt die identischen Achsen} {&&:neu}

  abstand_von_rechter_yachse := 0;
  for c := 1 to max do if graf_data[c].status and (graf_data[c].xursprung > WinWidth - rand - 1) then abstand_von_rechter_yachse := breite * 6;
  for c := 1 to max do {%Pk auskommentiert} if graf_data[c].status then
    {}
    begin
{ ident :=0;
    iden[c]:=0;
			if c >1 then
      begin
      ident :=0;
			for c2 :=1 to c-1 do
			IF graf_data[c2].status AND
	 (graf_data[c].ymin=graf_data[c2].ymin) AND
	 (graf_data[c].ymax=graf_data[c2].ymax) AND
	 (nullpunkt_x(graf_data[c])=nullpunkt_x(graf_data[c2])) THEN
         begin
         ident :=1;
          iden[c]:=1;
					end;
          end;}

      iden[c] := graf_ident[c];{ %B1 Aus Kompatibilit‰tsgr¸nden wird alte Variable weiterverwendet}
      if graf_ident[c] = 0 then

      begin{Koordinatensystem zeichnen, ohne Bezeichner}


        thepen := createpen(ps_solid, 1,graf_data[c].zfarbe);
        oldpen := SelectObject(PaintDC, thepen);

        if c = k then
        begin
          MoveTO(PaintDC, startpos.x + rand, startpos.y + graf_data[k].yursprung);
          LineTO(PaintDC, startpos.x + WinWidth - rand, startpos.y + graf_data[k].yursprung);
        end;
        MoveTO(PaintDC, startpos.x + graf_data[c].xursprung, startpos.y + rand);
        LineTO(PaintDC, startpos.x + graf_data[c].xursprung, startpos.y + WinHeight - rand);

{zus‰tzlich ‹bergabe einer Konstanten an bemassung, die angibt, ob rechts oder links beschriftet wird
				sowie der 1. aktiven x-Achse k (nur diese wird gezeichnet und beschriftet     ƒnderung C.Nieke 17.3.94 }

        CAchs := CAchs + Ord(Graf_data[c].status);
        IdAchs := IdAchs + graf_Ident[c];
        case CAchs of
          1: taconst := ta_right;
          2: taconst := ta_left;
        end;
        if (CAchs >= 3) then if (IdAchs = CAchs - 3) then taconst := ta_right
          else taconst := ta_left;

        bemassung(PaintDC, c, graf_data[c].xursprung, graf_data[k].yursprung, k, jj, ii, taconst);
        zehpot[c] := jj;
        SelectObject(PaintDC, oldpen);
        DeleteObject(thepen);
      end;

{ hier die 5 neuen Zeilen: wenn im feld xname bzw. yname nichts
			steht (d.h. es wurden keine Bezeichnungen fuer die Achsen
      eingegeben), einfach die Variablennamen der x- und y-Achse dorthin
      kopieren. }
      with graf_data[c] do
      begin
				if trim(xname) = '' then xname := getonlyvarname(xbez);
				if trim(yname) = '' then yname := getonlyvarname(ybez);
			end;

{ das wars. Ab jetzt nur noch alle .xbez in .xname und .ybez in .yname
			umwandeln. }
		end;

  {Ab hier werden nur noch die Bezeichner gesetzt}

  CAchs := 0;
  IdAchs := 0;
  AchsAb1 := 0;
  AchsAb2 := 0;{ %B1 verschiedene Z‰hler
  damit die Bezeichner richtig gesetzt werden kˆnnen}

  SelectObject(PaintDC, TheBoldfont);
  for c := 1 to max do if graf_data[c].status then
    begin
      CAchs := CAchs + Ord(Graf_data[c].status);
      IdAchs := IdAchs + graf_Ident[c];

			if iden[c] = 0 then
      begin
        xb := '';
        yb := '';
        if graf_data[c].xname[1] <> '@' then
        { < - hier }
				begin
          if c = k then
          begin
            str(graf_data[c].zfarbe, color);
						xb := '{' + color + '}' + getonlyvarname(graf_data[c].xname);{ < - hier }

            {Auskommentierung einer 2. Beschriftung f¸r die x-Achse }
(*   FOR c2:=c+1 TO max DO
      IF graf_data[c2].status AND (graf_data[c2].xname[1]<>'@') AND { < - }
				 (graf_data[c2].yursprung=graf_data[c].yursprung) AND
         (graf_data[c].xname<>graf_data[c2].xname) THEN             { < - }
      BEGIN
        str(graf_data[k].zfarbe, color);
        xb:=xb+', '+'{'+color+'}'+graf_data[c2].xname;          { < - }
        INSERT('@', graf_data[c2].xname, 1);                    { < - }
      END;
			*)

            { Beschriftung der x-Koordinate: immer unten    ƒnderung. C.Nieke 17.3.94 }
            jj := 1;
            if ii <> 1 then

						begin
              if ii > 1 then
              begin
                repeat
                  ii := ii / 10;
                  jj := jj + 1;
								until ii <= 1;
                str(round(jj - 1), jjstring);
                jjstring := '*10e' + jjstring;
                jlen := 5;
              end;
              if ii < 1 then
              begin
                repeat
									ii := ii * 10;
                  jj := jj + 1;
                until ii >= 1;
                str(round(jj - 1), jjstring);
                jjstring := '*10e-' + jjstring;
                jlen := 6;
              end;
            end;
            if (graf_data[c].yursprung > WinHeight div 2) then
            begin
              SetTextAlign(PaintDC, ta_right + ta_bottom);
              if jj <> 1 then xb := trim(xb) + trim(jjstring);
              MyTextOut(PaintDC, startpos.x + WinWidth - rand - abstand_von_rechter_yachse, startpos.y + graf_data[k].yursprung - breite * 1, xb, length(xb));{&SB112: ge‰ndert}
(*				 if jj<>1 then
			begin
        SelectObject(PaintDC, Thefont);
        MyTextOut(PaintDC, startpos.x+ WinWidth-rand-10*breite
									,startpos.y+graf_data[k].yursprung-breite*3,
        jjstring,jlen); {&SB112: ge‰ndert}
        SelectObject(PaintDC, TheBoldfont);
				end;*)
            end 
            else
            begin
              SetTextAlign(PaintDC, ta_right + ta_bottom);
              if jj <> 1 then xb := trim(xb) + trim(jjstring);
              MyTextOut(PaintDC, startpos.x + WinWidth - rand - abstand_von_rechter_yachse, startpos.y + graf_data[k].yursprung + breite * 8, xb, length(xb));
(*            if jj<>1 then
			begin
				SelectObject(PaintDC, Thefont);
        MyTextOut(PaintDC, startpos.x+ WinWidth-rand-10*breite
										,startpos.y+graf_data[k].yursprung+breite*9,jjstring,jlen);
        SelectObject(PaintDC, TheBoldfont);
        end;*)
            end;{%B1 dieses END vom Ende ¥Draw_Koordinatensystem¥ hierher kopiert}
          end;
        end;
        if graf_data[c].yname[1] <> '@' then
        { < - }
        begin
          yb := '';
					str(graf_data[c].zfarbe, color);
					if darstellung[1] then yb := yb + '{' + color + '}' + getonlyvarname(graf_data[c].yname);{ < - }
					if darstellung[2] then yb := yb + '{' + color + '}' + getonlyvarname(graf_data[c].yname) + ' ' + chr(39);{ < - }
					if darstellung[3] then yb := yb + '{' + color + '}' + getonlyvarname(graf_data[c].yname) + ' ' + chr(39) + chr(39);{ < - }
					if darstellung[4] then yb := yb + '{' + color + '}I(' + getonlyvarname(graf_data[c].yname) + ')';{ < - }

					{ y-Achsenbeschriftung der gleich skalierten Grˆﬂe mit in yb aufnehmen   ƒnderung: C.Nieke 17.3.94}

          if c < max then
          begin
            ident := 0;
            for c2 := c + 1 to max do if graf_data[c].status and graf_data[c2].status then 
              begin
                if (graf_data[c].ymin = graf_data[c2].ymin) and
                  (graf_data[c].ymax = graf_data[c2].ymax) and
                  (nullpunkt_x(graf_data[c]) = nullpunkt_x(graf_data[c2])) then ident := 1;
              end;
          end;
          if ident = 1 then
          begin
            for c2 := c + 1 to max do if graf_data[c2].status and (graf_data[c2].yname[1] <> '@') and { < - }
                (graf_data[c].ymin = graf_data[c2].ymin) and
                (graf_data[c].ymax = graf_data[c2].ymax) and
                {%B1         (Abs(graf_data[c2].xursprung-graf_data[c].xursprung)<40*rand) AND }
                (graf_data[c].yname <> graf_data[c2].yname) then
              { < - }
              begin
                str(graf_data[c2].zfarbe, color);
								if darstellung[1] then yb := yb + '{' + color + '}' + getonlyvarname(graf_data[c2].yname);{ < - }
								if darstellung[2] then yb := yb + '{' + color + '}' + getonlyvarname(graf_data[c2].yname) + ' ' + chr(39);{ < - }
								if darstellung[3] then yb := yb + '{' + color + '}' + getonlyvarname(graf_data[c2].yname) + ' ' + chr(39) + chr(39);{ < - }
								if darstellung[4] then yb := yb + '{' + color + '}I(' + getonlyvarname(graf_data[c2].yname) + ')';{ < - }
                INSERT('@', graf_data[c2].yname, 1);{ < - }
              end;
          end;


          jj := 1;
          if zehpot[c] <> 1 then

          begin
            if zehpot[c] > 1 then
            begin
              repeat
                zehpot[c] := zehpot[c] / 10;
								jj := jj + 1;

              until zehpot[c] <= 1;
              str(round(jj - 1), jjstring);
              jjstring := '*10e' + jjstring;

              jlen := 5;
            end;
            if zehpot[c] < 1 then
            begin
              repeat
								zehpot[c] := zehpot[c] * 10;

                jj := jj + 1;

              until zehpot[c] >= 1;
              str(round(jj - 1), jjstring);
              jjstring := '*10e-' + jjstring;

              jlen := 6;
            end;
          end;

          { Beschriftung der y-Achsen   ƒnderung %B1 }

          BezCount := 0;{ %B1 Wieviel Bezeichner sind in ¥yb¥ enthalten }
          for c3 := 1 to length(yb) do 
          begin
						if yb[c3] = '{' then Inc(BezCount);
					end;

					if graf_data[c].xursprung > WinWidth div 2 then
					begin
						if jj <> 1 then textcons := 5
						else textcons := 3;
						textcon := 3;

						if graf_data[c].yursprung >= Minimum(winheight div 2, MINIMUM_YURSPRUNG) then ny := rand + startpos.y + round((AchsAb1 + 1) * 2 * Hoehe_bemassung)
						else ny := endpos.y - round((AchsAb1 + 3) * Hoehe_bemassung);{&SB93: ge‰ndert}

						YB := Trim(YB);{ %B1 }
						SetTextAlign(PaintDC, ta_right + ta_bottom);
						if length(yb) > 150 then yb := '?????';
						if startpos.x < -1000 then startpos.x := -1000;{&CK-}
						if startpos.x > 3000 then startpos.x := 3000;{&CK-}
						if (abs(-1000.0 + startpos.x + graf_data[c].xursprung - breite * 1 * textcons) < 3000){&SB94: ge‰ndert} and (abs(-1000.0 + rand + startpos.y + (AchsAb1 + 1) * 2 * Hoehe_bemassung) < 3000) then {&CK-}

							if jj <> 1 then yb := trim(yb) + trim(jjstring);

						if graf_data[c].xursprung > WinWidth - rand - 1 then MyTextOut(PaintDC, startpos.x + graf_data[c].xursprung - abstand_von_rechter_yachse{*TRUNC(textcons)}, ny, yb, length(yb)){&SB94: ge‰ndert}
						else MyTextOut(PaintDC, startpos.x + graf_data[c].xursprung - breite{*TRUNC(textcons)}, ny, yb, length(yb));{&SB94: ge‰ndert}

(*        if jj<>1 then
			begin
				SelectObject(PaintDC, Thefont);

				MyTextOut(PaintDC, startpos.x+ graf_data[c].xursprung-breite*1*TRUNC(textcon)
					,ny, {&SB94: ge‰ndert}

				jjstring,jlen);
				SelectObject(PaintDC, TheBoldfont);
	end;*)
						AchsAb1 := AchsAb1 + BezCount;
					end
					else
					begin
						{%PK &CK die n‰chsten 2 Zeilen sind hinzugekommen.}
						c2 := 1;
						while not graf_data[c2].status and (c2 < max) do inc(c2);
						textcons := 3;
						textcon := 2 + 0.8 * length(trim(graf_data[c].yname));

						YB := Trim(YB);{ %B1 }
						SetTextAlign(PaintDC, ta_left + ta_bottom);
						if CAchs = 1 then
						begin
							if graf_data[c].yursprung >= minimum(winheight div 2, MINIMUM_YURSPRUNG) then ny := rand + startpos.y + round((CAchs) * 2 * Hoehe_bemassung)
							else ny := endpos.y - round((CAchs) * Hoehe_bemassung);{&SB93: ge‰ndert}

							if jj <> 1 then yb := trim(yb) + trim(jjstring);

							{%PK &CK} MyTextOut(PaintDC, startpos.x + graf_data[c2].xursprung + breite * 6{*TRUNC(textcons)}, ny, yb, length(yb)){&SB94: ge‰ndert}
						end
						else
						{%B1 f¸r die 4. Achse an aufw‰rts}
						begin
							if graf_data[c].yursprung >= minimum(winheight div 2, MINIMUM_YURSPRUNG) then ny := rand + startpos.y + 18 + round((AchsAb2 + 0) * 2.5 * Hoehe_bemassung)
							else ny := endpos.y + 18 - round((AchsAb2 + 0) * 1.5 * Hoehe_bemassung);{&SB93: ge‰ndert}

							if jj <> 1 then yb := trim(yb) + trim(jjstring);

							{%PK &CK} MyTextOut(PaintDC, startpos.x + graf_data[c2].xursprung + breite * 6{*TRUNC(textcons)}, ny, yb, length(yb));{&SB94: ge‰ndert}
						end;
(*         if jj<>1 then
				 begin
				 SelectObject(PaintDC, Thefont);
				 if CAchs =1 then
				 begin

					 if graf_data[c].yursprung>=winheight div 2 then ny:=rand+startpos.y+round((CAchs)*2*Hoehe_bemassung)
							else ny:=endpos.y-round((CAchs)*Hoehe_bemassung); {&SB93: ge‰ndert}

{%PK &CK} MyTextOut(PaintDC, startpos.x+ graf_data[c2].xursprung+
					 breite*(2*ROUND(textcon)+7)  {%B9}
					,ny,jjstring,jlen); {&SB94: ge‰ndert}

					end
										 else
					begin

					if graf_data[c].yursprung>=winheight div 2 then ny:=rand+startpos.y+18+round((AchsAb2+0)*2.5*Hoehe_bemassung)
						 else ny:=endpos.y+18-round((AchsAb2+0)*1.5*Hoehe_bemassung); {&SB93: ge‰ndert}

{%PK &CK} MyTextOut(PaintDC, startpos.x+ graf_data[c2].xursprung+
					 breite*(2*ROUND(textcon)+7)  {%B9}
					,ny,jjstring,jlen); {&SB94: ge‰ndert}

				end;

				SelectObject(PaintDC, TheBoldfont);
				end;*)
						AchsAb2 := AchsAb2 + BezCount;
					end;
				end;
				{end; dieses END nach oben kopiert}
			end;
		end;
	for c := 1 to max do with graf_data[c] do
		begin
			if xname[1] = '@' then Delete(xname, 1, 1);{ < - }
			if yname[1] = '@' then Delete(yname, 1, 1);{ < - }
		end;

	{ das war's }
end;

function grafenfenster.y_Achse(g: grafen): Integer;{&SB4: neu}
var
	tempx: Integer;
	d, St: Real48;
begin
	with G do
  begin{&SB58c: neu}
    d := xmax - xmin;
    if d = 0 then d := 100;
		St := (WinWidth - 2 * rand) / d;
(*    if d >= 1 then tempx := truncieren(rand - (xmin * St))
		else tempx := truncieren(xmin * St);*)
		tempx := truncieren(rand - (xmin * St));
  end;

  if tempx > winwidth - rand then y_achse := winwidth - rand - 1
  else if tempx < rand then y_achse := rand
  else y_achse := tempx;
end;

function grafenfenster.x_Achse(g: grafen): Integer;{&SB112: neu}
begin
  x_achse := g.yursprung;
  if (g.ymin < 0) and (g.ymax < 0) then x_achse := rand;
  if (g.ymin > 0) and (g.ymax > 0) then x_achse := winheight - rand;
end;

procedure grafenfenster.zeichnen(PaintDC: HDC);

  function exists(s: shortstring): BOOLEAN;
  var 
    f: file;
  begin
    {$I-}
    assignfile(f, s);
    reset(f);
    if ioresult = 0 then
    begin
      exists := True;
      closefile(f);
    end
    else exists := False;
    {$I+}
  end;
var
  c: Integer;
  v: file;
  d, l: textfile;
  curr_values, curr_list, curr_dat, curr_datTemp: shortstring;{&&:curr_datTemp neu}
  curr_data_store: Integer;
  curr_status: array[1..max] of Boolean;{&&:neu}
begin
  if not running then
  begin
    grafen_einrichten;
    draw_koordinatensystem(paintdc);
    if draw[0] then update_chart(PaintDC, True);
    curr_values := valuefile;
    curr_list := graphdat_file;
    curr_dat := range_wrkfile;
    curr_datTemp := range_wrkfilekop;{&&:neu}
    curr_data_store := data_store;
    {    for c:=1 to max do curr_status[c]:=False;}
    {    for c:=1 to max do curr_status[c]:=Temp_status[c];}

    if draw[1] then
    begin
      if (exists(values_1) and exists(list_1) and exists(dat_1)) then
      begin
        data_store := 1;
        valuefile := values_1;
        graphdat_file := list_1;
//        range_wrkfile := dat_1;
//        range_wrkfilekop := dat_1;
{%B6 richtige Anzahl derVariablen f¸r
																			Ablagen bestimmen da diese Information
																			in GetVarData aus dem range_wrkfilekop
																			gelesen wird.}

        for c := 1 to max do Temp_status[c] := Graf_data[c].status;{&SB71: ge‰ndert}

        GetVarData;
        {GetMaxVar; }

        for c := 1 to max do Graf_data[c].status := Temp_status[c];{&SB71: neu}

//        grafen_einrichten;
//        draw_koordinatensystem(PaintDC);
        update_chart(PaintDC, False);
      end;
    end;
    if draw[2] then
    begin
      if (exists(values_2) and exists(list_2) and exists(dat_2)) then
      begin
        data_store := 2;
        valuefile := values_2;
        graphdat_file := list_2;
//        range_wrkfile := dat_2;
//        range_wrkfilekop := dat_2;{%B6 }

        for c := 1 to max do Temp_status[c] := Graf_data[c].status;{&SB71: ge‰ndert}

        GetVarData;
        {        GetMaxVar; }

        for c := 1 to max do Graf_data[c].status := Temp_status[c];{&SB71: neu}

//        grafen_einrichten;
//        draw_koordinatensystem(PaintDC);
        update_chart(PaintDC, False);
      end;
    end;
    if draw[3] then
    begin
      if (exists(values_3) and exists(list_3) and exists(dat_3)) then
      begin
        data_store := 3;
        valuefile := values_3;
        graphdat_file := list_3;
//        range_wrkfile := dat_3;
//        range_wrkfilekop := dat_3;{%B6}

        for c := 1 to max do Temp_status[c] := Graf_data[c].status;{&SB71: ge‰ndert}

        GetVarData;
        {        GetMaxVar;}

        for c := 1 to max do Graf_data[c].status := Temp_status[c];{&SB71: neu}

//        grafen_einrichten;
//        draw_koordinatensystem(PaintDC);
        update_chart(PaintDC, False);
      end;
    end;
    if draw[4] then
    begin
      if (exists(values_4) and exists(list_4) and exists(dat_4)) then
      begin
        data_store := 4;
        valuefile := values_4;
        graphdat_file := list_4;
//        range_wrkfile := dat_4;
//        range_wrkfilekop := dat_4;{%B6}

        for c := 1 to max do Temp_status[c] := Graf_data[c].status;{&SB71: ge‰ndert}

        GetVarData;
        {        GetMaxVar;}

        for c := 1 to max do Graf_data[c].status := Temp_status[c];{&SB71: neu}

//        grafen_einrichten;
//        draw_koordinatensystem(PaintDC);
        update_chart(PaintDC, False);
      end;
    end;
    valuefile := curr_values;
    graphdat_file := curr_list;
    range_wrkfile := curr_dat;
    range_wrkfilekop := curr_datTemp;
    data_store := curr_data_store;

    {  for c:=1 to max do Graf_data[c].status:=curr_status[c];}

    for c := 1 to max do Temp_status[c] := Graf_data[c].status;{&SB71: ge‰ndert}

    GetVarData;

    for c := 1 to max do Graf_data[c].status := Temp_status[c];{&SB71: neu}

//    First := True;
    if hkern = 0 then First := True;
  end;
  if markiert then zeichne_marken(PaintDC);
  if s_nullpunkt.markiert then zeichne_nullpunkt(paintdc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(paintdc, nur_e);
end;

procedure grafenfenster.grafen_einrichten;{&&:ab 'c' neue Variablen}
var 
  moved, Count, count2, c, c2, AchsenCount, IdentCount: Integer;
  procedure ursprung_bestimmen(var g: grafen);
  begin
    g.xursprung := nullpunkt_x(g);
    g.yursprung := nullpunkt_y(g);
    g.xnull := nullpunkt_x(g);
    g.ynull := nullpunkt_y(g);
  end;
  procedure faktoren_bestimmen(var g: grafen);
  begin
    with g do
		begin
      {%PK Absturzbremse eingebaut:}
      if not (xmax - xmin = 0) then fx := (WinWidth - 2 * rand) / (xmax - xmin)
      else fx := (WinWidth - 2 * rand);
      if not (ymax - ymin = 0) then fy := (WinHeight - 2 * rand) / (ymax - ymin)
      else fy := (WinHeight - 2 * rand);
    end;
  end;
begin
  for Count := 1 to max do with graf_data[Count] do
    begin
      {%PK auskommentiert} if status then
      {}
      begin
{CheckMaxMin(xmin,xmax);
      CheckMaxMin(ymin,ymax);   %B1 Dieses wird sp‰ter durchgef¸hrt, }
        xursprung := 0;
        yursprung := 0;
        fx := 0;
        fy := 0;
        ursprung_bestimmen(graf_data[Count]);
      end;
    end;



{ Achsenaufteilung f¸r Graphen unabh‰ngig von Skalierung
	 ƒnderung C.Nieke 17.3.94
   %B1 nochmal ge‰ndert} {&&:énderungen bis nÑchstes %B1 und weiter}

  for c := 1 to max do if graf_data[c].status then
    begin
      graf_ident[c] := 0;
      if c > 1 then
      begin
        graf_ident[c] := 0;
        for c2 := 1 to c - 1 do if graf_data[c2].status and
            (graf_data[c].ymin = graf_data[c2].ymin) and
            (graf_data[c].ymax = graf_data[c2].ymax) and
            (nullpunkt_x(graf_data[c]) = nullpunkt_x(graf_data[c2])) then
          begin
            graf_ident[c] := 1;
          end;
      end;
    end;

  AchsenCount := 0;
  IdentCount := 0;
  for Count := 1 to max do if graf_data[Count].status then
    begin
      graf_data[Count].yursprung := x_achse(graf_data[Count]);

      AchsenCount := AchsenCount + Ord(graf_data[Count].status);
      IdentCount := IdentCount + graf_ident[Count];
      case AchsenCount - IdentCount of
        1: graf_data[Count].xursprung := y_achse(graf_data[Count]);{&SB4: ge‰ndert}
        2: graf_data[Count].xursprung := WinWidth - rand;
        3: graf_data[Count].xursprung := WinWidth - rand;
        4: graf_data[Count].xursprung := y_achse(graf_data[Count]);{&SB4: diese und die n‰chsten 4 Zeilen wurden ge‰ndert}
        5: graf_data[Count].xursprung := round(-1.5 * y_achse(graf_data[Count]));
        6: graf_data[Count].xursprung := round(-4 * y_achse(graf_data[Count]));
        7: graf_data[Count].xursprung := round(-6 * y_achse(graf_data[Count]));
        8: graf_data[Count].xursprung := round(-9 * y_achse(graf_data[Count]));
      end;
    end;

(* moved:=0;
  FOR count:=1 TO max-1 DO
		FOR count2:=count+1 TO max DO
      IF graf_data[count].status AND graf_data[count2].status AND
        (graf_data[count].xursprung=graf_data[count2].xursprung) THEN
      BEGIN
        IF (graf_data[count].ymin<>graf_data[count2].ymin) OR
           (graf_data[count].ymax<>graf_data[count2].ymax) THEN
	BEGIN
            if moved=0 then
            begin
              graf_data[count ].xursprung:=WinWidth-rand;
              graf_data[count2].xursprung:=rand;

            moved:=1;
            end else
						begin
						 graf_data[count].xursprung:=WinWidth-rand
            end;
	END;

          END;      *)
  moved := 0;
  for Count := 1 to max do for count2 := Count + 1 to max do if graf_data[Count].status and graf_data[count2].status and
        (graf_data[Count].yursprung = graf_data[count2].yursprung) then
      begin
        if (graf_data[Count].xmin <> graf_data[count2].xmin) or
          (graf_data[Count].xmax <> graf_data[count2].xmax) then
        begin
          if moved = 0 then
          begin
            graf_data[Count].yursprung := WinHeight - rand;
            graf_data[count2].yursprung := rand;

            moved := 0;
          end 
          else
          begin
            graf_data[Count].yursprung := graf_data[Count].yursprung + moved * hoehe_bemassung;
          end;
        end;
      end;
  { %B1 Die n‰chsten 24 Zeilen sind probeweise auskommentiert}
{ FOR count:=1 TO max DO
    FOR count2:=count+1 TO max DO
      IF graf_data[count].status AND graf_data[count2].status AND
	 (graf_data[count].xmin=graf_data[count2].xmin) AND
	 (graf_data[count].xmax=graf_data[count2].xmax) AND
	 (graf_data[count].yursprung<>graf_data[count2].yursprung) AND
	 (nullpunkt_y(graf_data[count])=nullpunkt_y(graf_data[count2])) THEN
			BEGIN
	IF graf_data[count].yursprung=nullpunkt_y(graf_data[count])
				THEN graf_data[count2].yursprung:=graf_data[count].yursprung
	ELSE graf_data[count].yursprung:=graf_data[count2].yursprung;
  END; 
  FOR count:=1 TO max DO
    FOR count2:=count+1 TO max DO
      IF graf_data[count].status AND graf_data[count2].status AND
	 (graf_data[count].ymin=graf_data[count2].ymin) AND
	 (graf_data[count].ymax=graf_data[count2].ymax) AND
	 (graf_data[count].xursprung<>graf_data[count2].xursprung) AND
	 (nullpunkt_x(graf_data[count])=nullpunkt_x(graf_data[count2])) THEN
      BEGIN
	IF graf_data[count].xursprung=nullpunkt_x(graf_data[count])
        THEN graf_data[count2].xursprung:=graf_data[count].xursprung
	ELSE graf_data[count2].xursprung:=graf_data[count].xursprung;
  END; }

  {F¸r 5.Graph muﬂ freier Achse gefunden werden   ƒnderung C.Nieke 17.3.94 }
  { %B1 wird anders gelˆst}
{if max >4 then
			begin
      for count2 :=1 to 4 do
      begin
      if count2 <> 3 then
      IF graf_data[count2].status AND
	 (graf_data[3].ymin=graf_data[count2].ymin) AND
	 (graf_data[3].ymax=graf_data[count2].ymax) AND
	 (nullpunkt_x(graf_data[3])=nullpunkt_x(graf_data[count2])) THEN
						graf_data[5].xursprung:=WinWidth-rand;
				end;
        end; }

  for Count := 1 to max do with graf_data[Count] do
    begin
      {%PK auskommentieren} if status then
      {}
      begin
        { %B1 Grafen d¸rfen ausserhalb liegen, besonders der 5. und hˆher}
{IF xursprung<rand THEN xursprung:=rand;
			IF yursprung<rand THEN yursprung:=rand;
      IF xursprung>WinWidth-rand THEN xursprung:=WinWidth-rand;
			IF yursprung>WinHeight-rand THEN yursprunf:=WinHeight-rand;}
        Faktoren_bestimmen(graf_data[Count]);
      end;
    end;
end;

procedure grafenfenster.loeschen(DC: HDC);
begin{loeschen}
  if not pakmaform.global_zwischenspeichern then rectangle(DC, startpos.x, startpos.y, endpos.x, endpos.y);
  {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
  if markiert then loesche_marken(DC);
end;{loeschen}



procedure grafenfenster.save_new_range(n: Integer; min, max: Real48);
var
  Source, dest: textfile;
  line, mins, maxs: shortstring;
  c: Integer;
begin
  assignfile(Source, range_wrkfile);
  rename(Source, graf_tempfile);
  reset(Source);
  assignfile(dest, range_wrkfile);
  rewrite(dest);
  for c := 1 to n do
  begin
    readln(Source, line);
    writeln(dest, line);
  end;
  str(min: 4: 6, mins);
  str(max: 4: 6, maxs);
  while length(mins) < entry do mins := mins + ' ';
  while length(maxs) < entry do maxs := maxs + ' ';
  readln(Source, line);
  line := COPY(line, 1,2 * entry) + mins + maxs + COPY(line, 4 * entry + 1,entry);
  writeln(dest, line);
  while not EOF(Source) do
  begin
    readln(Source, line);
    writeln(dest, line);
  end;
  closefile(Source);
  closefile(dest);

  datei_loeschen(graf_tempfile);{&SB123: ge‰ndert}
end;

procedure grafenfenster.scale_x;
var 
  c: Integer;
begin
  for c := 1 to max do with graf_data[c] do if status and (xrmin <> id_undefiniert) then
      {&CK15f:Zeile erweitert}
      begin
        if (xrmin = xrmax) or (abs(xrmin) > 2e37) or (abs(xrmax) > 2e37) then {&&:neu}
          messagedlg('Fehler Xrmin/Xrmax', mtError, [mbOK], 0){&&:neu}
        else 
        begin
          checkgrenzen(xrmin, xrmax);
          xmin := xrmin;
          xmax := xrmax;
          save_new_range(xachse, xmin, xmax);
        end;
      end;
end;

procedure grafenfenster.scale_y;
var 
  c: Integer;
begin
  for c := 1 to max do with graf_data[c] do if status and (yrmin <> id_undefiniert) then
      {&CK15g:Zeile erweitert}
      begin
        if (yrmin = yrmax) or (abs(yrmin) > 2e37) or (abs(yrmax) > 2e37) then {&&:neu}
          messagedlg('Fehler yrmin/yrmax', mtError, [mbOK], 0){&&:neu}
        else 
        begin
          checkgrenzen(yrmin, yrmax);
          ymin := yrmin;
          ymax := yrmax;
          save_new_range(yachse, ymin, ymax);
        end;
      end;
end;

procedure grafenfenster.scale_both;
var 
  c: Integer;
begin
  for c := 1 to max do with graf_data[c] do if status and (xrmin <> id_undefiniert) and (yrmin <> id_undefiniert) then
        if (xrmin = xrmax) or (abs(xrmin) > 2e37) or (abs(xrmax) > 2e37) or (yrmin = yrmax) or (abs(yrmin) > 2e37) or (abs(yrmax) > 2e37) then {&&:neu}
          messagedlg('Fehler Xrmin/Yrmax', mtError, [mbOK], 0){&&:neu}
    else 
    begin
      checkgrenzen(xrmin, xrmax);
    xmin := xrmin;
    xmax := xrmax;
    save_new_range(xachse, xmin, xmax);
    checkgrenzen(yrmin, yrmax);
    ymin := yrmin;
    ymax := yrmax;
    save_new_range(yachse, ymin, ymax);
  end;
end;

procedure grafenfenster.AusgabenInit;
var 
  c: Integer;
begin
  First := True;
  for c := 1 to max do Temp_status[c] := Graf_data[c].status;{&SB71: ge‰ndert}
  GetVarData;
  for c := 1 to max do Graf_data[c].status := Temp_status[c];{&SB71: neu}
end;

function Grafenfenster.Eigenschaften(Ap: TForm): Boolean;
var 
	c: Integer;
begin
	Pakmaform.AusschneidenFenster := nil;
  if Pakmaform.VerschiebenListe <> nil then Dispose(Pakmaform.VerschiebenListe, Done);
  Pakmaform.VerschiebenListe := nil;
  Eigenschaften := False;
  for c := 1 to max do eigen.GraphAuswahl[c] := Graf_data[c].status;

(* dlg_grafendarstellung.parent_graph:=@self;
 dlg_grafendarstellung.cid_gd_show_f.checked:=eigen.show_f;
 dlg_grafendarstellung.cid_gd_show_diff1.checked:=eigen.show_diff1;
 dlg_grafendarstellung.cid_gd_show_diff2.checked:=eigen.show_diff2;
 dlg_grafendarstellung.cid_gd_show_integral.checked:=eigen.show_integral;
 dlg_grafendarstellung.cid_gd_show_average.checked:=eigen.show_average;
 dlg_grafendarstellung.cid_gd_scale_x.checked:=eigen.scale_x;
 dlg_grafendarstellung.cid_gd_scale_y.checked:=eigen.scale_y;
 dlg_grafendarstellung.cid_current.down:=(CheckFile(valuefile) AND CheckFile(graphdat_file) AND CheckFile(range_wrkfile));
 dlg_grafendarstellung.cid_store_1.down:=(CheckFile(values_1) AND CheckFile(list_1) AND CheckFile(dat_1));
 dlg_grafendarstellung.cid_store_2.down:=(CheckFile(values_2) AND CheckFile(list_2) AND CheckFile(dat_2));
 dlg_grafendarstellung.cid_store_3.down:=(CheckFile(values_3) AND CheckFile(list_3) AND CheckFile(dat_3));
 dlg_grafendarstellung.cid_store_4.down:=(CheckFile(values_4) AND CheckFile(list_4) AND CheckFile(dat_4));
 dlg_grafendarstellung.cid_draw_current.checked:=draw[0];
 dlg_grafendarstellung.cid_draw_1.checked:=draw[1];
 dlg_grafendarstellung.cid_draw_2.checked:=draw[2];
 dlg_grafendarstellung.cid_draw_3.checked:=draw[3];
 dlg_grafendarstellung.cid_draw_4.checked:=draw[4];
 dlg_grafendarstellung.ename.text:=name;
 dlg_grafendarstellung.ebreite.value:=endpos.x-startpos.x+1;
 dlg_grafendarstellung.ehoehe.value:=endpos.y-startpos.y+1;*)

	grapheneigenschaftenform.parent_graph := @self;
	pakmaform.enabled := False;
	ebenenform.enabled := False;
	animationselementeuebersichtform.enabled := False;
	neueelementeform.enabled := False;
	grapheneigenschaftenform.show;
	eigenschaften := true;
end;

function Grafenfenster.Give_Scale(x_Bez, y_bez, bez: shortstring; var x0, y0: Integer): Real48;
var
	i: Integer;
	savestatus: Boolean;
begin{Give_Scale}
	{writeln('Suche nach Graphen-‹bereinstimmung mit ',x_bez,' -> ',y_bez,' #',bez);}
	i := 0;
	Give_scale := 0;
	repeat
		inc(i);
  until ((gross(graf_data[i].xbez) = gross(x_bez)) and (gross(graf_data[i].ybez) = gross(y_bez))) or (i = max);
  { writeln('Graph-Record gefunden: Nr.',i);}

  x0 := startpos.x;
  y0 := startpos.y;
  if not (i = max) then
  begin
    savestatus := graf_data[i].status;{Sicherstellen, daﬂ Faktoren berechnet sind !}
    graf_data[i].status := True;
    grafen_einrichten;
    graf_data[i].status := savestatus;
    {writeln('Vergleiche #',bez,'# mit #',graf_data[i].xbez'# und #'graf_data[i].ybez,'#');}
    if gross(graf_data[i].xbez) = gross(trim(bez)) then Give_scale := graf_data[i].fx;
    if gross(graf_data[i].ybez) = gross(trim(bez)) then Give_scale := graf_data[i].fy;
    x0 := startpos.x + graf_data[i].xnull;
    y0 := startpos.y + graf_data[i].ynull;
	end;
end;{Give_Scale}


{%PK neu}
procedure Grafenfenster.Element_Kopieren(var P: PElement);
var 
  Elem: PGrafenfenster;
begin
  Elem := new(PGrafenfenster, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  Elem^.eigen := eigen;
  Elem^.maxvar := maxvar;
  Elem^.anzgraf := anzgraf;
  Elem^.running := running;
  Elem^.First := First;
  Elem^.standard := standard;
  Elem^.standard_typ := standard_typ;
  Elem^.standard_color := standard_color;
  Elem^.startpunkt_x := startpunkt_x;
  Elem^.startpunkt_y := startpunkt_y;
  Elem^.endpunkt_x := endpunkt_x;
  Elem^.endpunkt_y := endpunkt_y;
  Elem^.startpunkt_ok := startpunkt_ok;
  Elem^.endpunkt_ok := endpunkt_ok;
  Elem^.graf_data := graf_data;
  Elem^.Temp_Status := Temp_Status;
  Elem^.darstellung := darstellung;
  Elem^.graf_ident := graf_ident;
  Elem^.TheFont := TheFont;
  Elem^.TheBoldFont := TheBoldFont;
  Elem^.HElement := HElement;

  P := Elem;
end;

procedure grafenfenster.setze_referenz_2(ref_p: TVerb_punkt; var vpos: PPoint);
begin{setze_referenz_2}
  if (Integer(ref_p) <= max) then vpos := @graf_data[maximum(1,Integer(ref_p))].ursprung 
  else vpos := NIL;
end;{setze_referenz_2}

procedure grafenfenster.verschiebe_rel_nullpunkt;
var 
  pz: Longint;
begin
	if Pakmaform.Sperre_Eingaben <> seKeine then exit;
  for pz := 1 to max do if graf_data[pz].status then
    begin
			graf_data[pz].ursprung.x := graf_data[pz].xursprung + startpos.x;
      graf_data[pz].ursprung.y := graf_data[pz].yursprung + startpos.y;
    end
  else
  begin
    graf_data[pz].ursprung.x := startpos.x;
    graf_data[pz].ursprung.y := startpos.y;
  end;
  for pz := 0 to tgedit(fparent).liste.Count - 1 do
  begin
    if (pelement(tgedit(fparent).liste.items[pz]).s_s.st.typ = absolut) and not pelement(tgedit(fparent).liste.items[pz]).s_s.st.null_noch_setzen and
      (pelement(tgedit(fparent).liste.items[pz]).s_s.st.ref_index <> -1) and (pelement(tgedit(fparent).liste.items[pelement(tgedit(fparent).liste.items[pz]).s_s.st.ref_index]) = @self) then
    begin
      pelement(tgedit(fparent).liste.items[pz]).s_s.st.ref_punkt := pelement(tgedit(fparent).liste.items[pz]).s_s.st.ref_punkt;
      pelement(tgedit(fparent).liste.items[pz]).s_s.st.null := l2s(pgrafenfenster(@self).graf_data[minimum(max, Integer(pelement(tgedit(fparent).liste.items[pz]).s_s.st.ref_punkt))].ursprung);
    end;
    if (pelement(tgedit(fparent).liste.items[pz]).e_s.st.typ = absolut) and not pelement(tgedit(fparent).liste.items[pz]).e_s.st.null_noch_setzen and
      (pelement(tgedit(fparent).liste.items[pz]).e_s.st.ref_index <> -1) and (pelement(tgedit(fparent).liste.items[pelement(tgedit(fparent).liste.items[pz]).e_s.st.ref_index]) = @self) then
    begin
      pelement(tgedit(fparent).liste.items[pz]).e_s.st.null := l2s(pgrafenfenster(@self).graf_data[minimum(max, Integer(pelement(tgedit(fparent).liste.items[pz]).e_s.st.ref_punkt))].ursprung);
    end;
    if pelement(tgedit(fparent).liste.items[pz]).typ = ed_vektor_reihe then
    begin
      if (pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.typ = absolut) and not pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.null_noch_setzen and
				(pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.ref_index <> -1) and (pelement(tgedit(fparent).liste.items[pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.ref_index]) = @self) then
			begin
				pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.null := l2s(pgrafenfenster(@self).graf_data[minimum(max, Integer(pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.ref_punkt))].ursprung);
			end;
		end;
	end;
end;

procedure Grafenfenster.Zeichne_marken(DC: HDC);
var
	stift, alterstift: hpen;
	pinsel, alterpinsel: hbrush;
	lopin: TLogbrush;
begin{Zeichne_marken}
	lopin.lbstyle := bs_null;{&SB102: ge‰ndert}
	pinsel := createbrushindirect(lopin);
	stift := createpen(ps_solid, 1, clRed);

	alterstift := selectobject(DC, stift);
	alterpinsel := selectobject(DC, Pinsel);

	rectangle(DC, startpos.x - 5, startpos.y, endpos.x + 5, endpos.y + 15);

	selectobject(DC, alterpinsel);
	selectobject(DC, alterstift);
	deleteobject(Stift);
	deleteobject(pinsel);
	inherited;
//	Zeichne_Rahmen(DC, startpos.x - 5, startpos.y, endpos.x + 5, endpos.y + 15, 1,farbe);
end;{Zeichne_marken}

procedure Grafenfenster.Loesche_marken(DC: HDC);
var
	stift, alterstift: hpen;
	pinsel, alterpinsel: hbrush;
	lopin: TLogbrush;
begin{Loesche_marken}
	lopin.lbstyle := bs_null;{&SB102: ge‰ndert}
	pinsel := createbrushindirect(lopin);
	stift := createpen(ps_solid, 1, clWhite);

	alterstift := selectobject(DC, stift);
	alterpinsel := selectobject(DC, Pinsel);

	rectangle(DC, startpos.x - 5, startpos.y, endpos.x + 5, endpos.y + 15);

	selectobject(DC, alterpinsel);
	selectobject(DC, alterstift);
	deleteobject(Stift);
	deleteobject(pinsel);
	inherited;
//	Zeichne_Rahmen(DC, startpos.x - 5, startpos.y, endpos.x + 5, endpos.y + 15, 0,clltgray);
end;{Loesche_marken}

end.
