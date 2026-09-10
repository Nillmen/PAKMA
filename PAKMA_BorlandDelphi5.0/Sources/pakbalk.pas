{&SB29: belegten Arbeitsspeicher wieder freigeben}
{----Korrekturen bis 21.3.97---------------------------------}
{&CK7: Balken ohne Bezeichnung wird verhindert (Absturzgefahr)
{&CK6abc: Bereichsgrenzen werden Åber PAKGLOB.LOADDATA ermittelt, so da· auch
       eventuelle Referenzen berÅcksichtigt werden. Der vorige Aufruf von
       Loaddata bei Init funktioniert nicht, da der Variablenbezug erst
       spÑter festgelegt wird.
{&CK5: Wert-Zuordnung etwas einheitlicher
{&CK4a-d: Balken werden nicht mehr bis zur Null gezeichnet, wenn die Skala
       die Null Åberhaupt nicht enthÑlt
{&CK3: Unsichtbare Skala wird nicht wei· gezeichnet, sondern Åberhaupt nicht.
{&CK2: Speicherung der Attribute Farbwechsel/öberlauf funktioniert wieder.
       Ursache war öberschreiben durch fehlerhafte Stringoperation}
{------------------------------------------------------------}
{&CK1:  Variablenliste wird jetzt aus VarlistFeld^ statt Feld^ ausgelesen}

{noch zu beseitigender Fehler: erster Balken hat keine
Achsenbeschriftung in schwarz, sondern in der KomplementÑrfarbe zur
Balkenfarbe}
{énderung: achsen_einrichten bekommt Default-Werte, falls zu dem Variablen-
           namen keine Werte existieren (d.h. unbekannter Variablenname)}



{************************************************
 *             P A K M A  f¸r Windows           *
 *                                              *
 *               Unit PAKBALK                   *
 ************************************************

 Diese Unit stellt das Objekt Balkendarstellung zur Verf¸gung
}


unit pakbalk;

interface

uses Windows, SysUtils, Classes, Graphics, Forms, Controls, Menus,
  StdCtrls, Dialogs, Buttons, Messages, ExtCtrls, ComCtrls,
  wintypes, winprocs, elemente, pakconst, pakglob, pakobj;

type
  BDaten = record
    xachse, yachse: Word;
    zfarbe, afarbe: Longint;
    xmin, ymin, xmax, ymax, fx, fy: Real48;
    {xrmin, yrmin, xrmax, yrmax, x_, y_: real48;}
    {yd_: ARRAY[1..4] OF real48;}
    status: Boolean;
    xname, yname, xbez, ybez: String[255];
    typ, xursprung, yursprung, xnull, ynull, WWrand: Smallint;
  end;



  PBalkenEigenRec = ^TBalkenEigenRec;
  TBalkenEigenRec = record
    variable: array[0..20] of Char;
    Ausrichtung: Smallint;
    Mit_Ueberlauf: Boolean;
    Farbwechsel: Boolean;
    Bfarbe: TcoloR;
    Bfarbname: String[15];
    Afarbe: TcoloR;
    Afarbname: String[15];
  end;


  PBalken = ^TBalken;
  TBalken = object(TBasisAusgabe)
    aus_var: TVarBezug;
    eigen: TBalkenEigenRec;
    graf_data: BDaten;{analog dem Array in PAKGRAF}
    xc, yc: Integer;
    altwert: Real48;
    TheFont, TheBoldFont: HFont;
    BezeichnerObenRechts: Boolean;
    {		 handleParent: HWnd;}
    constructor INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
    destructor done; virtual;
    procedure Zeichnen(DC: HDC); virtual;
    procedure Loeschen(DC: HDC); virtual;
    procedure Zeichne_Animation(PaintDC: HDC); virtual;
    function Eigenschaften(Ap: TForm): Boolean; virtual;
    function Give_Scale(bez: shortstring; var x0, y0: Integer): Real48; virtual;{&CK-}
    procedure AusgabeInit; virtual;
    function nullpunkt_x(g: BDaten): Integer;
    function nullpunkt_y(g: BDaten): Integer;
    function xk(xr: Real48): Integer;
    function yk(yr: Real48): Integer;
    function WinWidth: Integer;
    function WinHeight: Integer;
    procedure DrawScale(PaintDC: HDC);
    procedure achsen_einrichten;
    procedure draw_koordinatensystem(PaintDC: HDC);

    procedure Element_Kopieren(var P: PElement); virtual;
  end;



var
  ausgabewindow: HWnd;
{   debugparent:pwindowsobject;
    debugmessage:shortstring;}

  {PROCEDURE Debug1(message:shortstring) ;}


implementation

uses msutils, febalken, pakmain, fdebug, pakgraf, fpakout;

const
  breite_bemassung = 50;
  hoehe_bemassung = 10;
  breite = 5;
  Achsbreite = 30;
  rand = 10;{PK% habe rand ge‰ndert, sonst Balken nur strich auf Skala}

  {********************}
  {*  Balkenanzeige   *}
  {********************}

constructor TBalken.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
var 
  Source, range: textfile;
  mylogfont: TLogFont;
  c, err: Integer;
  line, typname, Bfarbname: shortstring;
  mstr: array[0..80] of Char;
  str: array[0..2 * entry + 4] of Char;
begin
  {handleParent:=HWindowP;} {debug}
  Telement.Init(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  typ := ed_Balken;
  eigen.ausrichtung := id_hor;
  eigen.Bfarbname := {$ifdef usa}'black'{$else}
    {$ifdef fra}'noir'{$else}'schwarz'{$endif}{$endif};
  eigen.Bfarbe := f_schwarz;
  eigen.Afarbname := {$ifdef usa}'black'{$else}
    {$ifdef fra}'noir'{$else}'schwarz'{$endif}{$endif};
  eigen.Afarbe := f_schwarz;
  eigen.Mit_Ueberlauf := False;
  eigen.Farbwechsel := False;
  graf_data.status := True;
  graf_data.xbez := '';
  graf_data.ybez := '';
  {getvardata}
  with graf_data do
  begin
    xbez := trim(COPY(line, 1,entry));
    ybez := trim(COPY(line, entry + 1,entry));
{       IF (NOT loaddata(xbez, xachse, xname, xmin, xmax)) OR
  	   (NOT loaddata(ybez, yachse, yname, ymin, ymax)) THEN} {&CK6a: Funktionsaufruf verhindert}
    status := False;
  end;
  assignfile(Source, range_wrkfile);
  {$I-} reset(Source);{$I+}
  if ioresult <> 0 then with graf_data do
    begin
      xachse := 0;
      yachse := 0;
      xmin := -1;
      ymin := -1;
      xmax := 1;
      ymax := 1;
      xname := '';
      yname := '';
    end
  else closefile(Source);{&CK-: fehlte. Kann zu Pufferknappheit fÅhren.}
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
  eigen.variable := '';
  aus_var.Name := '';
  in_hintergrund_zeichnen := False;
  BezeichnerObenRechts := True;
end;

destructor tbalken.done;
begin
  deleteobject(thefont);
  deleteobject(theboldfont);
  telement.done;
end;

function TBalken.Eigenschaften(Ap: TForm): Boolean;
var 
  inhalt: array[0..20] of Char;
  winwid, winhei, i: Integer;
  tempstring: String;
  str1, _str: array[0..50] of Char;
  bigfarbname: String[15];
  Source: textfile;
  line: String;
begin
	Pakmaform.AusschneidenFenster := nil;
  if Pakmaform.VerschiebenListe <> nil then Dispose(Pakmaform.VerschiebenListe, Done);
  Pakmaform.VerschiebenListe := nil;
  Eigenschaften := False;
  StrPCopy(eigen.variable, aus_var.Name);

  dlg_balkendarstellung.cid_gr_varliste.items.Clear;

  assignfile(Source, range_wrkfile);
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then
  begin
    readln(Source, line);
    while not EOF(Source) do
    begin
      readln(Source, line);
			dlg_balkendarstellung.cid_gr_varliste.items.add(getonlyvarname(COPY(line, 1,entry)));
		end;
		closefile(Source);
	end;
	if dlg_balkendarstellung.cid_gr_varliste.Items.IndexOf(getonlyvarname(eigen.variable)) >= 0 then dlg_balkendarstellung.cid_gr_varliste.Text := GetOnlyVarArray(eigen.variable)
  else dlg_balkendarstellung.cid_gr_varliste.Text := '[ konstant ]=1';

(* if (eigen.variable<>'*') and (eigen.variable<>'') then dlg_balkendarstellung.cid_gr_varliste.items.add(eigen.variable);
   for i:=1 to Variable_MaxAnzahl do
     begin
     tempstring := VarlistFeld^.varName[i];     {&CK1:Feldname geÑndert(3x)}
     if VarlistFeld^.Dimension[i]>1 then tempstring:=VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anhÑngen}
     if tempstring <> '' then if isnewitem(dlg_balkendarstellung.cid_gr_varliste,tempstring) then dlg_balkendarstellung.cid_gr_varliste.items.add(tempstring);
     end;

  dlg_balkendarstellung.cid_gr_varliste.itemindex:=0;*)
  dlg_balkendarstellung.cid_farbe.items.Clear;
  dlg_balkendarstellung.cid_afarbe.items.Clear;
  for i := 1 to 50 do str1[i] := chr(0);
  tempstring := eigen.Bfarbname;
  Delete(tempstring, 14,length(tempstring));
  setfarbe(dlg_balkendarstellung.cid_farbe, eigen.bfarbe);
  dlg_balkendarstellung.cid_farbe.Items.add({$ifdef usa}'invisible'{$else}'unsichtbar'{$endif});
  if dlg_balkendarstellung.cid_farbe.ItemIndex = 1 then dlg_balkendarstellung.cid_farbe.ItemIndex := 8;
  if dlg_balkendarstellung.cid_farbe.ItemIndex = -1 then dlg_balkendarstellung.cid_farbe.ItemIndex := 1;
  for i := 1 to 50 do str1[i] := chr(0);
  tempstring := eigen.Afarbname;
  Delete(tempstring, 14,length(tempstring));
  {  writeln(tempstring);}
  dlg_balkendarstellung.cid_afarbe.items.Clear;
  dlg_balkendarstellung.cid_afarbe.items.add({$ifdef usa}'black'{$else}
    {$ifdef fra}'noir'{$else}'schwarz'{$endif}{$endif});
	dlg_balkendarstellung.cid_afarbe.items.add({$ifdef usa}'white'{$else}
    {$ifdef fra}'blanc'{$else}'weiﬂ'{$endif}{$endif});
  dlg_balkendarstellung.cid_afarbe.items.add({$ifdef usa}'blue'{$else}
    {$ifdef fra}'bleu'{$else}'blau'{$endif}{$endif});
  dlg_balkendarstellung.cid_afarbe.items.add({$ifdef usa}'red'{$else}
    {$ifdef fra}'rouge'{$else}'rot'{$endif}{$endif});
  if eigen.afarbe = f_schwarz then dlg_balkendarstellung.cid_afarbe.ItemIndex := 0;
  if eigen.afarbe = f_weiss then dlg_balkendarstellung.cid_afarbe.ItemIndex := 1;
  if eigen.afarbe = f_blau then dlg_balkendarstellung.cid_afarbe.ItemIndex := 2;
  if eigen.afarbe = f_rot then dlg_balkendarstellung.cid_afarbe.ItemIndex := 3;
  if eigen.Ausrichtung = id_vert then dlg_balkendarstellung.rid_vert.Checked := True
  else dlg_balkendarstellung.rid_hor.Checked := True;
  if eigen.Mit_Ueberlauf then dlg_balkendarstellung.cid_overflow_visible.Checked := True;
  if eigen.Farbwechsel then dlg_balkendarstellung.cid_changecolor.Checked := True;
  dlg_balkendarstellung.ename.Text := Name;
  dlg_balkendarstellung.element := @self;
  dlg_balkendarstellung.ebreite.Value := endpos.x - startpos.x + 1;
  dlg_balkendarstellung.ehoehe.Value := endpos.y - startpos.y + 1;
  dlg_balkendarstellung.rObenRechts.Checked := BezeichnerObenRechts;
  dlg_balkendarstellung.rUntenLinks.Checked := not BezeichnerObenRechts;
  if dlg_balkendarstellung.showmodal = mrOk then
  begin
    Name := dlg_balkendarstellung.ename.Text;
    if dlg_balkendarstellung.cid_gr_varliste.Text = '[ konstant ]=1' then strpcopy(eigen.variable, '')
    else strpcopy(eigen.variable, dlg_balkendarstellung.cid_gr_varliste.Text);
    eigen.bfarbname := dlg_balkendarstellung.cid_farbe.Text;
    bigfarbname := big(trim(eigen.Bfarbname));
    if dlg_balkendarstellung.cid_farbe.ItemIndex = 8 then eigen.bfarbe := f_weiss
		else eigen.bfarbe := getfarbe(dlg_balkendarstellung.cid_farbe.ItemIndex);
    if dlg_balkendarstellung.cid_farbe.ItemIndex = 1 then eigen.bfarbe := f_keine;
    eigen.afarbname := dlg_balkendarstellung.cid_afarbe.Text;
    bigfarbname := big(trim(eigen.Afarbname));
    eigen.afarbe := getfarbe(dlg_balkendarstellung.cid_afarbe.ItemIndex);
    if dlg_balkendarstellung.rid_hor.Checked then eigen.ausrichtung := id_hor;
    if dlg_balkendarstellung.rid_vert.Checked then eigen.ausrichtung := id_vert;
    eigen.Mit_Ueberlauf := dlg_balkendarstellung.cid_overflow_visible.Checked;
  	eigen.Farbwechsel := dlg_balkendarstellung.cid_changecolor.Checked;
    aus_var.Name := eigen.variable;
    aus_var.nummer := varnum(aus_var.Name);
    eigenschaften := True;
    endpos.x := dlg_balkendarstellung.ebreite.Value + startpos.x - 1;
    endpos.y := dlg_balkendarstellung.ehoehe.Value + startpos.y - 1;
	  BezeichnerObenRechts := dlg_balkendarstellung.rObenRechts.Checked;
    if (dlg_balkendarstellung.rid_hor.Checked) = (winheight > winwidth) then
    {winwidth< ->winheigth}
    begin
      winwid := winwidth;
      winhei := winheight;
      startpos.x := (startpos.x + endpos.x - winhei) div 2;
      endpos.x := startpos.x + winhei;
      startpos.y := (startpos.y + endpos.y - winwid) div 2;
      endpos.y := startpos.y + winwid;
    end;
  end;
end;


function Tbalken.xk(xr: Real48): Integer;
begin
  with graf_data do xk := truncieren(xnull + xr * fx);
end;

function Tbalken.yk(yr: Real48): Integer;
begin
  with graf_data do yk := truncieren(ynull - yr * fy);
end;

function Tbalken.WinWidth: Integer;
begin
  WinWidth := endpos.x - startpos.x;
end;

function Tbalken.WinHeight: Integer;
begin
  WinHeight := endpos.y - startpos.y;
end;



procedure TBalken.Zeichnen(DC: HDC);
begin
  DrawScale(DC);
  altwert := 0;
  Zeichne_Animation(DC);
	if markiert then zeichne_marken(DC);
  if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;

procedure TBalken.Loeschen(DC: HDC);
var 
  pin, altpin: HBrush;
  stift, altstift: HPen;
begin{loeschen}
  pin := Getstockobject(White_brush);
  stift := GetStockobject(White_pen);
  altpin := selectobject(DC, pin);
  altstift := selectobject(DC, stift);
  rectangle(DC, startpos.x, startpos.y, endpos.x, endpos.y);
  if markiert then loesche_marken(DC);
  Selectobject(DC, altpin);
  Selectobject(DC, altstift);
end;{loeschen}



procedure TBalken.AusgabeInit;
begin{AusgabeInit}
  TElement.AusgabeInit;
  aus_var.nummer := varnum(aus_var.Name);
end;{AusgabeInit}


procedure TBalken.drawscale(PaintDC: HDC);
var
	c: Integer;
	x, y, l: Integer;
	angle: Integer;
	st: shortstring;
	s: array[0..20] of Char;
begin
	SetTextAlign(PaintDC, ta_center);
	achsen_einrichten;
	if graf_data.zfarbe <> f_weiss then draw_koordinatensystem(PaintDC);{&CK3:nur noch bedingte AusfÅhrung}
end;


procedure TBalken.Zeichne_Animation(PaintDC: HDC);{Wert=varvalue[aus_var.nummer];}
var
	stift, alterstift: hpen;
  pinsel, alterpinsel: hbrush;
  lopin: TLogbrush;
  recht: Trect;
  wert, lwert, nullwert: Real48;{&CK4a:Nullwert ergÑnzt}
  sgn: Integer;
  overflow, f_rand: Real48;
begin
{&CK5: In dieser Prozedur jeweils VARLISTE.MIN[AUS_VAR.NUMMER] durch
 GRAF_DATA.XMIN geÑndert; ebenso fÅr MAX. Nîtig fÅr referenzierte Variablen.}
  {sowie restliche VARVALUE[AUS_VAR.NUMMER] in WERT bzw. FELD^.ARRAYVALUE_BY_NAME(AUS_VAR.NAME);}
	if (aus_var.nummer > 0) and (eigen.Bfarbe <> f_weiss) then
  begin
    wert := Feld^.ArrayValue_by_Name(aus_var.Name);
    {varvalue[aus_var.nummer];}
    overflow := 0;
    if (eigen.ausrichtung = id_hor) then f_rand := rand / graf_data.fx
    else f_rand := rand / graf_data.fy;
    Nullwert := 0;{&CK4b:9 Zeilen neu}
    if graf_data.xmin > 0 then 
    begin
      Nullwert := graf_data.xmin;
      if wert < Nullwert then wert := Nullwert;
    end;
    if graf_data.xmax < 0 then 
    begin
      Nullwert := graf_data.xmax;
      if wert > Nullwert then wert := Nullwert;
    end;
    if wert < graf_data.xmin then
    begin
      if eigen.mit_Ueberlauf then if wert < graf_data.xmin - f_rand then overflow := graf_data.xmin - f_rand
        else overflow := wert;
      wert := graf_data.xmin;
    end;
    if wert > graf_data.xmax then
    begin
      if eigen.mit_Ueberlauf then if wert > graf_data.xmax + f_rand then overflow := graf_data.xmax + f_rand
        else overflow := wert;
      wert := graf_data.xmax;
    end;
    if not eigen.mit_Ueberlauf then overflow := 0;
    {farbig zeichnen}
    begin
      if (eigen.ausrichtung = id_hor) then with graf_data do rechteck(startpos.x + xk(Nullwert), Startpos.y + rand, startpos.x + xk(wert), endpos.y - Achsbreite - rand{*}, recht){&CK4c}
      else with graf_data do rechteck(Startpos.x + rand + 1{*} + Achsbreite, startpos.y + yk(Nullwert), endpos.x - rand, startpos.y + yk(wert), recht);{&CK4d}
      lopin.lbstyle := bs_solid;
      {       lopin.lbcolor := eigen.Bfarbe;} {&&...}
      if eigen.farbwechsel and (wert < 0) then
      begin
      	if eigen.Bfarbe <> f_rot then lopin.lbcolor := f_rot
        else lopin.lbcolor := f_schwarz
      end
      else {Normalfall} lopin.lbcolor := eigen.Bfarbe;{...&&}
      pinsel := createbrushindirect(lopin);
      stift := createpen(ps_solid, 1,lopin.lbcolor);
      alterstift := selectobject(PaintDC, stift);
      alterpinsel := selectobject(PaintDC, Pinsel);
      rectangle(PaintDC, recht.left, recht.top, recht.right, recht.bottom);
      selectobject(PaintDC, alterpinsel);
      selectobject(PaintDC, alterstift);
      deleteobject(Stift);
      deleteobject(pinsel);
    end;
    if overflow <> 0 then
    {&&...}
    {öberlauf zeichnen}
    begin
      if (eigen.ausrichtung = id_hor) then with graf_data do rechteck(startpos.x + xk(wert), Startpos.y + rand, startpos.x + xk(overflow), endpos.y - Achsbreite - rand{*}, recht)
      else with graf_data do rechteck(Startpos.x + rand + 1{*} + Achsbreite, startpos.y + yk(wert), endpos.x - rand, startpos.y + yk(overflow), recht);
      lopin.lbstyle := bs_solid;
      if (eigen.Bfarbe = f_rot) xor (eigen.farbwechsel and (wert < 0)) then lopin.lbcolor := f_gelb
      else {Normalfall} lopin.lbcolor := f_rot;
      pinsel := createbrushindirect(lopin);
      stift := createpen(ps_solid, 1,f_rot);
      alterstift := selectobject(PaintDC, stift);
      alterpinsel := selectobject(PaintDC, Pinsel);
      rectangle(PaintDC, recht.left, recht.top, recht.right, recht.bottom);
      selectobject(PaintDC, alterpinsel);
      selectobject(PaintDC, alterstift);
      deleteobject(Stift);
      deleteobject(pinsel);
    end;{...&&}
    if (abs(wert) < abs(altwert)) or (wert * altwert < 0) then
    begin{öberhang lîschen}
      if wert * altwert >= 0 then if overflow = 0 then lwert := wert
        else lwert := overflow
      else lwert := 0;
      if wert > 0 then sgn := 1 
      else sgn := -1;
      sgn := 0;
      if (eigen.ausrichtung = id_hor) then with graf_data do rechteck(startpos.x + xk(lwert) + sgn, Startpos.y + rand, startpos.x + xk(altwert), endpos.y - Achsbreite - rand{*}, recht)
      else with graf_data do rechteck(Startpos.x + rand + 1{*} + Achsbreite, startpos.y + yk(lwert) - sgn, endpos.x - rand, startpos.y + yk(altwert), recht);
      lopin.lbstyle := bs_solid;
      lopin.lbcolor := f_weiss;
      pinsel := createbrushindirect(lopin);
      stift := createpen(ps_solid, 1,f_weiss);
      alterstift := selectobject(PaintDC, stift);
      alterpinsel := selectobject(PaintDC, Pinsel);
      rectangle(PaintDC, recht.left, recht.top, recht.right, recht.bottom);
      selectobject(PaintDC, alterpinsel);
      selectobject(PaintDC, alterstift);
      deleteobject(Stift);
      deleteobject(pinsel);
    end;
    if overflow = 0 then altwert := wert 
    else altwert := overflow;
  end;
end;





{Procedure TZRechteck.Zeichnen(DC :HDC);
var stift, alterstift : hpen;
    pinsel, alterpinsel :hbrush;
    lopin : TLogbrush;
    recht :Trect;
begin
  rechteck(startpos.x,startpos.y,endpos.x,endpos.y,recht);
  lopin.lbstyle := bs_solid;
  lopin.lbcolor := f_farbe;
  pinsel := createbrushindirect(lopin);
	stift := createpen(ps_solid,1,l_farbe);
	alterstift := selectobject(DC,stift);
  alterpinsel := selectobject(DC,Pinsel);

  rectangle(DC,recht.left,recht.top,recht.right,recht.bottom);

	selectobject(DC,alterpinsel);
  selectobject(DC,alterstift);
  deleteobject(Stift);
  deleteobject(pinsel);
  if markiert then Zeichne_marken(DC);
end;  {Zeichnen}


{Procedure TZRechteck.Loeschen(DC :HDC);
var stift, alterstift : hpen;
    pinsel, alterpinsel :hbrush;
    lopin : TLogbrush;
		recht :Trect;
begin
  rechteck(startpos.x,startpos.y,endpos.x,endpos.y,recht);
	lopin.lbstyle := bs_solid;
  lopin.lbcolor := f_weiss;
  pinsel := createbrushindirect(lopin);
  stift := createpen(ps_solid,1,f_weiss);
  alterstift := selectobject(DC,stift);
  alterpinsel := selectobject(DC,Pinsel);

  rectangle(DC,recht.left,recht.top,recht.right,recht.bottom);

  selectobject(DC,alterpinsel);
  selectobject(DC,alterstift);
  deleteobject(Stift);
  deleteobject(pinsel);
  if markiert then loesche_marken(DC);
end;  {loeschen}

procedure tbalken.draw_koordinatensystem(PaintDC: HDC);
var
  x, y, ident, ll, jlen, CAchs, IdAchs, BezCount, ny: Integer;
  AchsAb1, AchsAb2, c3: Integer;
  jj, ii: Real48;
  textcons, textcon: Real48;
  xb, yb, color, jjstring: String;
  thepen, oldpen: hpen;
  taconst: Word;
  mylogfont: TLogFont;
  abstand_von_rechter_yachse: Integer;
  iden: Integer;
  zehpot: Real48;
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
  procedure bemassung(DC: HDC; x, y: Integer; var jj, ii: Real48; taconst: Word);
  var
    Count, textcons: Integer;
    bem: shortstring;
    c, diff: Real48;
    xmin_bemass, ymin_bemass, xmax_bemass, ymax_bemass: Real48;
    bemass1_hlp, bemass2_hlp: Real48;
    anz, kanz, maxanz: Integer;
    bemstr: array[0..8] of Char;
    taconst1: Word;
  begin
    with graf_data do

    begin{Bemassung}

      xmin_bemass := xmin;
      ymin_bemass := ymin;
      xmax_bemass := xmax;
      ymax_bemass := ymax;

      CheckMaxMin(xmin_bemass, xmax_bemass);
      CheckMaxMin(ymin_bemass, ymax_bemass);

      SetTextColor(DC, graf_data.zfarbe);
      {X-Achse Bemassung beginnen}
      maxanz := truncieren((WinWidth - 2 * rand) / (breite_bemassung / 2));
      diff := Abs(xmax_bemass - xmin_bemass);
      ii := 1;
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
          if eigen.Ausrichtung = id_hor then TextOut(DC, startpos.x + xk(c * ii), startpos.y + truncieren(y + 1.5 * breite), bemstr, length(bem));
        end
        else
        begin
          SetTextAlign(DC, ta_Center + ta_Bottom);
          if eigen.Ausrichtung = id_hor then TextOut(DC, startpos.x + xk(c * ii), startpos.y + truncieren(y + 5 * breite), bemstr, length(bem));
        end;
        if eigen.Ausrichtung = id_hor then
        begin
          MoveTO(DC, startpos.x + xk(c * ii), startpos.y + y - breite);
          LineTO(DC, startpos.x + xk(c * ii), startpos.y + y + breite);
        end;
        c := c + (diff / anz);

      until (c > xmax_bemass / ii + 0.009) and (c > xmin_bemass / ii + 0.009);
    end;
    {Bemassung der Y-Achse beginnen}

    maxanz := truncieren((WinHeight - 2 * rand) / (hoehe_bemassung * 2)); // !Graph!
    diff := Abs(ymax_bemass - ymin_bemass);
    jj := 1;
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

        if yk(c * jj) - hoehe_bemassung div 2 <= winheight - rand then
        begin
          if eigen.Ausrichtung = id_vert then TextOut(DC, startpos.x + x + truncieren(1.5 * breite) + textcons * 3, startpos.y + yk(c * jj) - hoehe_bemassung DIV 2,
              bemstr, length(bem));
          if eigen.Ausrichtung = id_vert then
          begin
            if taconst = ta_left then
            begin
              {nur obere bzw. untere Teilstriche zeichnen  ƒnderung C.Nieke 17.3.94 }
              MoveTO(DC, startpos.x + x - breite, startpos.y + yk(c * jj));
              LineTO(DC, startpos.x + x, startpos.y + yk(c * jj));
            end
            else
            begin
              MoveTO(DC, startpos.x + x, startpos.y + yk(c * jj));
              LineTO(DC, startpos.x + x + breite, startpos.y + yk(c * jj));
            end;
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
        if yk(c * jj) - hoehe_bemassung div 2 <= winheight - rand then
        begin
          if eigen.Ausrichtung = id_vert then TextOut(DC, startpos.x + x - truncieren(1.5 * breite) + textcons * 3, startpos.y + yk(c * jj) - hoehe_bemassung DIV 2,
              bemstr, length(bem));
          if eigen.Ausrichtung = id_vert then
          begin
            if taconst1 = ta_right then
            begin
              MoveTO(DC, startpos.x + x - breite, startpos.y + yk(c * jj));
              LineTO(DC, startpos.x + x, startpos.y + yk(c * jj));
            end
            else
            begin
              MoveTO(DC, startpos.x + x, startpos.y + yk(c * jj));
              LineTO(DC, startpos.x + x + breite, startpos.y + yk(c * jj));
            end;
          end;
        end;
      end;

      c := c + (diff / anz);

    until (c > ymax_bemass / jj + 0.001) and (c > ymin_bemass / jj + 0.001);
  end;{Bemassung}
begin{Draw_Koordinatensystem}
  SelectObject(PaintDC, Thefont);
  thepen := createpen(ps_solid, 1,graf_data.zfarbe);
  oldpen := SelectObject(PaintDC, thepen);
  if eigen.Ausrichtung = id_hor then
  begin
    MoveTO(PaintDC, startpos.x + rand, startpos.y + graf_data.yursprung);
    LineTO(PaintDC, startpos.x + WinWidth - rand, startpos.y + graf_data.yursprung);
  end;
  if eigen.Ausrichtung = id_vert then
  begin
    MoveTO(PaintDC, startpos.x + graf_data.xursprung, startpos.y + rand);
    LineTO(PaintDC, startpos.x + graf_data.xursprung, startpos.y + WinHeight - rand);
  end;
  bemassung(PaintDC, graf_data.xursprung, graf_data.yursprung, ii, jj, ta_right);
  zehpot := jj;
  jj := 1;
  if zehpot <> 1 then

  begin
    if zehpot > 1 then
    begin
      repeat
        zehpot := zehpot / 10;
        jj := jj + 1;

      until zehpot <= 1;
      str(round(jj - 1), jjstring);
      jjstring := '*10e' + jjstring;

      jlen := 5;
    end;
    if zehpot < 1 then
    begin
      repeat
        zehpot := zehpot * 10;

        jj := jj + 1;

      until zehpot >= 1;
      str(round(jj - 1), jjstring);
      jjstring := '*10e-' + jjstring;
    end;
  end;

  SelectObject(PaintDC, oldpen);
  DeleteObject(thepen);

  with graf_data do
  begin
		if trim(xname) = '' then xname := getonlyvarname(xbez);
		if trim(yname) = '' then yname := getonlyvarname(ybez);
  end;

  SelectObject(PaintDC, TheBoldfont);
  if True{CK-}{graf_data.status} then
  begin
    xb := '';
    yb := '';
    if (graf_data.xname[1] <> '@') and (eigen.Ausrichtung = id_hor) then
    begin
      str(graf_data.zfarbe, color);{&CK-}
			xb := '{' + color + '}' + getonlyvarname(graf_data.xname);
			if jj <> 1 then xb := trim(xb) + trim(jjstring);
			if BezeichnerObenRechts then
			begin
				SetTextAlign(PaintDC, ta_right + ta_top);
				MyTextOut(PaintDC, endpos.x - 1, startpos.y - 1, xb, length(xb));
			end
			else
			begin
				SetTextAlign(PaintDC, ta_right + ta_bottom);
				MyTextOut(PaintDC, endpos.x - 1, endpos.y - 1, xb, length(xb));
			end;
		end;
		if (graf_data.yname[1] <> '@') and (eigen.Ausrichtung = id_vert) then
		begin
			str(graf_data.zfarbe, color);
			yb := '{' + color + '}' + getonlyvarname(graf_data.yname);{&CK-}
			if jj <> 1 then yb := trim(yb) + trim(jjstring);
			if BezeichnerObenRechts then
			begin
				SetTextAlign(PaintDC, ta_right + ta_top);
				MyTextOut(PaintDC, endpos.x - 1, startpos.y - 1, yb, length(yb));
			end
			else
			begin
				SetTextAlign(PaintDC, ta_left + ta_top);
				MyTextOut(PaintDC, startpos.x + 1, startpos.y - 1, yb, length(yb));
			end;
		end;
	end;
	with graf_data do
	begin
		if xname[1] = '@' then Delete(xname, 1, 1);
		if yname[1] = '@' then Delete(yname, 1, 1);
	end;
end;

(*PROCEDURE Tbalken.draw_koordinatensystem(PaintDC:HDC);
VAR c,c2, x, y: integer;
		xb, yb, color: shortstring;
		thepen,oldpen :hpen;

	PROCEDURE MyTextOut(DC: HDC; x, y: integer; s: shortstring; l: integer);
	VAR c, e: integer;
			r: longint;
			nstr: ARRAY[0..100] OF char;
			ss: shortstring;
	BEGIN
		c:=1;
		REPEAT
        ss:='';
				WHILE (s[c]<>'{') AND (c<=l) DO
        BEGIN
          ss:=ss+s[c];
          INC(c);
        END;
        IF length(ss)>0 THEN
        BEGIN
          StrPCopy(nstr, ss);
          TextOut(DC, x, y, nstr, {length(graf_data.yname)}Length(ss));
          y:=y+Hoehe_Bemassung*2;
        END;
        IF s[c]='{' THEN
        BEGIN
          ss:='';
          WHILE s[c]<>'}' DO
          BEGIN
						INC(c);
            ss:=ss+s[c];
          END;
          ss[length(ss)]:=' ';
          ss:=trim(ss);
          val(ss, r, e);
					SetTextColor(DC, r);
          INC(c);
        END;
    UNTIL c>l;
  END;

  PROCEDURE bemassung(DC: HDC; x,y: integer);
  VAR count: Integer;
      bem: shortstring;
      c, diff: real48;
      anz, maxanz : Integer;
      bemstr: ARRAY[0..8] OF char;
	BEGIN
    WITH graf_data DO
    BEGIN
			SetTextColor(DC, graf_data.zfarbe);

      IF eigen.Ausrichtung = id_hor THEN BEGIN
        MoveTOex(paintdc,startpos.x + rand, startpos.y+graf_data.yursprung,nil);
        LineTO(PaintDC, startpos.x + WinWidth-rand,startpos.y+ graf_data.yursprung);
        maxanz := (WinWidth-2*rand) DIV breite_bemassung;
        diff := Abs(xmax-xmin);
        anz  := 100;
        REPEAT
          DEC(anz);
        UNTIL  (anz=3) OR ((truncieren((diff/anz)*100)=(diff/anz)*100) AND (anz<maxanz));
        IF xmin<xmax THEN c:=xmin
	             ELSE c:=xmax;
        REPEAT
          Str(C:5:2, bem);
          WHILE (((bem[length(bem)]='0') AND (pos('.',bem)>0)) OR (bem[length(bem)]='.'))
						DO bem:=COPY(bem,1,length(bem)-1);
          StrPCopy(bemstr, bem);
          SetTextAlign(DC, ta_Center+ta_Top);
          TextOut(DC, startpos.x + xk(c), startpos.y + truncieren(y+1.5*breite), bemstr, length(bem));
          MoveTOex(DC,startpos.x+ xk(c), startpos.y + y-breite,nil);
	  LineTO(DC,startpos.x+ xk(c), startpos.y + y+breite);
					c:=c+(diff/anz);
        UNTIL (c>xmax) AND (c>xmin);
        END;

      IF eigen.Ausrichtung = id_vert THEN BEGIN
        MoveTOex(PaintDC, startpos.x + graf_data.xursprung, startpos.y + rand,nil);
        LineTO(PaintDC, startpos.x + graf_data.xursprung, startpos.y + WinHeight-rand);
        maxanz := truncieren((WinHeight-2*rand)/(hoehe_bemassung*1.5));
        diff := Abs(ymax-ymin);
        anz  := 100;
        REPEAT
          IF anz>1 THEN DEC(anz);
				UNTIL ((anz=2) OR ((truncieren((diff/anz)*100)=(diff/anz)*100) AND (anz<maxanz)));
        IF ymin<ymax THEN c:=ymin
	  	     ELSE c:=ymax;
				REPEAT
          Str(C:5:2, bem);
					WHILE (((bem[length(bem)]='0') AND (pos('.',bem)>0)) OR (bem[length(bem)]='.'))
						DO bem := COPY(bem,1,length(bem)-1);
		StrPCopy(bemstr, bem);
		SetTextAlign(DC, ta_right);
		TextOut(DC,  startpos.x +x-truncieren(1.5*breite), startpos.y + yk(c)-hoehe_bemassung DIV 2, bemstr, length(bem));
					MoveTOex(DC, startpos.x + x-breite, startpos.y+yk(c),nil);
		LineTO(DC, startpos.x + x+breite, startpos.y+yk(c));
					c:=c+(diff/anz);
				UNTIL (c>ymax) AND (c>ymin);
			END;
		END;   {with graf_data}
	END;  {bemassung}

BEGIN   {balken.draw_koordinatensystem}
	SelectObject(PaintDC, Thefont);
	c:=1;
	thepen := createpen(ps_solid,1,graf_data.zfarbe);
	oldpen := SelectObject(PaintDC,thepen);

{ Die folgenden 4 Zeilen gehîren zur Bema·ung und sind nach dort verschoben}
{ MoveTO(PaintDC, startpos.x + rand, startpos.y+graf_data.yursprung);
  LineTO(PaintDC, startpos.x + WinWidth-rand,startpos.y+ graf_data.yursprung);}

{   MoveTO(PaintDC, startpos.x + graf_data.xursprung, startpos.y + rand);
  LineTO(PaintDC, startpos.x + graf_data.xursprung, startpos.y + WinHeight-rand);}
  bemassung(PaintDC, graf_data.xursprung, graf_data.yursprung);
  SelectObject(PaintDC,oldpen);
  DeleteObject(thepen);

  WITH graf_data DO
  BEGIN
    IF trim(xname)='' THEN xname:=xbez;
		IF trim(yname)='' THEN yname:=ybez;
	END;

	SelectObject(PaintDC, TheBoldfont);
	IF TRUE {CK-}{graf_data.status} THEN
	BEGIN
		xb:='';
		yb:='';
		IF (graf_data.xname[1]<>'@') AND (eigen.Ausrichtung = id_hor) THEN
		BEGIN
			str(graf_data.zfarbe, color);       {&CK-}
			xb:='{'+color+'}'+trim(graf_data.xname);
			SetTextAlign(PaintDC, ta_right+ta_top);
			MyTextOut(PaintDC, endpos.x-1, startpos.y-1, xb, length(xb));
		END;
		IF (graf_data.yname[1]<>'@') AND (eigen.Ausrichtung = id_vert) THEN
		BEGIN
			str(graf_data.zfarbe, color);
			yb:='{'+color+'}'+trim(graf_data.yname);  {&CK-}
			SetTextAlign(PaintDC, ta_right+ta_top);
			MyTextOut(PaintDC, endpos.x-1, startpos.y-1, yb, length(yb));
		END;
	END;
	WITH graf_data DO
	BEGIN
		IF xname[1]='@' THEN DELETE(xname, 1, 1);
		IF yname[1]='@' THEN DELETE(yname, 1, 1);
	END;
END;    {balken.draw_koordinatensystem}*)


function Tbalken.Nullpunkt_X(G: BDaten): Integer;
var 
  d, St: Real48;
begin
  with G do 
  begin
    d := xmax - xmin;
    St := (WinWidth - 2 * rand) / d;
    Nullpunkt_X := truncieren(rand - (xmin * St));
  end;
end;

function Tbalken.Nullpunkt_Y(G: BDaten): Integer;
var 
  d, St: Real48;
begin
  with G do 
  begin
    d := ymax - ymin;
    St := (WinHeight - 2 * rand) / d;
    Nullpunkt_Y := truncieren(WinHeight - rand + (ymin * St));
  end;
end;


procedure Tbalken.achsen_einrichten;
var 
  st1, st2, temp2, temp3: shortstring;
begin
  if (Endpos.x > Startpos.x) and (Endpos.x - Startpos.x < Achsbreite + 2 * Rand) then Endpos.x := Startpos.x + Achsbreite + 2 * Rand;
  if (Endpos.x < Startpos.x) and (Startpos.x - Endpos.x < Achsbreite + 2 * Rand) then Startpos.x := Endpos.x + Achsbreite + 2 * Rand;
  if (Endpos.y > Startpos.y) and (Endpos.y - Startpos.y < Achsbreite + 2 * Rand) then Startpos.y := Endpos.y - Achsbreite - 2 * Rand;
  if (Endpos.y < Startpos.y) and (Startpos.y - Endpos.y < Achsbreite + 2 * Rand) then Endpos.y := Startpos.y - Achsbreite - 2 * Rand;
  with graf_data do
  begin
    zfarbe := eigen.Afarbe;

    xmax := varliste^.max[aus_var.nummer];{&SB126: ge‰ndert}
    xmin := varliste^.min[aus_var.nummer];
    ymax := varliste^.max[aus_var.nummer];
    ymin := varliste^.min[aus_var.nummer];

{      xname:=varliste.name[aus_var.nummer]; xbez:='';
      yname:=varliste.name[aus_var.nummer]; ybez:='';}
    xname := aus_var.Name;
    xbez := '';
    yname := aus_var.Name;
    ybez := '';

    temp2 := xbez;
    temp3 := ybez;
    if (not loaddata(xname, xachse, temp2, xmin, xmax)) or {&CK6b:2 Zeilen neu}
      (not loaddata(yname, yachse, temp3, ymin, ymax)) then status := False;
    xbez := temp2;
    ybez := temp3;
    if trim(xbez) <> '' then xname := xbez;{&CK6c:2 Zeilen neu}

    if aus_var.nummer = 0{Variable z.Zt. nicht bekannt} then 
    begin
      xmin := 0;
      xmax := 1;
      ymin := 0;
      ymax := 1;
      xname := aus_var.Name;
      yname := aus_var.Name;
    end;
    xachse := 0;
    yachse := 0;
    if xmin = xmax then xmax := xmin + 1;
    if ymin = ymax then ymax := ymin + 1;
    if eigen.ausrichtung = id_hor then 
    begin
      xursprung := nullpunkt_x(graf_data);{verwendet fÅr Bemassung}
      yursprung := WinHeight - Achsbreite - rand;
    end;
    if eigen.ausrichtung = id_vert then 
    begin
      xursprung := Achsbreite + rand;
      yursprung := nullpunkt_y(graf_data);
    end;
    xnull := xursprung;{verwendet fÅr Koordinatenfunktion xk}
    ynull := yursprung;
    if xursprung < rand then xursprung := rand;
    if yursprung < rand then yursprung := rand;
    if xursprung > WinWidth - rand then xursprung := WinWidth - rand;
    if yursprung > WinHeight - rand then yursprung := WinHeight - rand;
    fx := (WinWidth - 2 * rand) / (xmax - xmin);
    fy := (WinHeight - 2 * rand) / (ymax - ymin);
  end;
end;

function TBalken.Give_Scale(bez: shortstring; var x0, y0: Integer): Real48;
var 
  i: Integer;
  savestatus: Boolean;
begin{Give_Scale}
  savestatus := graf_data.status;{Sicherstellen, daﬂ Faktoren berechnet sind !}
  graf_data.status := True;
  achsen_einrichten;
  graf_data.status := savestatus;

  if trim(StrPas(eigen.variable)) = trim(bez) then 
  begin
    if eigen.ausrichtung = id_hor then Give_scale := graf_data.fx;
    if eigen.ausrichtung = id_vert then Give_scale := graf_data.fy;
  end
  else Give_scale := 1e-20;{ist 0 ohne Ausgabe einer Fehlermeldung}
  x0 := startpos.x + graf_data.xnull;
  y0 := startpos.y + graf_data.ynull;
end;{Give_Scale}


{%PK neu}
procedure TBalken.Element_Kopieren(var P: PElement);
var
  Elem: PBalken;
begin
  Elem := new(PBalken, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  Elem^.aus_var := aus_var;
  Elem^.eigen := eigen;
  Elem^.graf_data := graf_data;
  Elem^.xc := xc;
  Elem^.yc := yc;
  Elem^.altwert := altwert;
  Elem^.BezeichnerObenRechts := BezeichnerObenRechts;
//  Elem^.TheFont := TheFont;
//  Elem^.TheBoldFont := TheBoldFont;
  {Elem^.handleParent:=HWindowParent;}

  P := Elem;
end;


end.type
  PBalken_diag = ^TBalken_diag;
  TBalken_diag = object(Tdialog)

    ausgabe: PBalkenEigenRec;
    varialiste: PCombobox;
    Bfarbe: PCombobox;
    Afarbe: PCombobox;
    Mit_Ueberlauf: TCheckBox;
    Farbwechsel: TCheckBox;
    constructor Init(AParent: PWindowsObject; AName: PChar; OutPut: PBalkenEigenRec);
    destructor Done; virtual;
    procedure SetUpWindow; virtual;
    procedure overflow_visible(var Msg: TMessage); virtual id_first + id_overflow_visible;
    procedure changecolor(var Msg: TMessage); virtual id_first + id_changecolor;
    procedure OK(var Msg: TMessage); virtual id_first + id_ok;
    procedure Hilfe(var Msg: TMessage); virtual id_first + IDHelp;
  end;

procedure TBalken_diag.Overflow_visible(var Msg: TMessage);
begin
  ausgabe^.Mit_Ueberlauf := not ausgabe^.Mit_Ueberlauf;
  DefWndProc(Msg);
end;

procedure TBalken_diag.changecolor(var Msg: TMessage);
begin
  ausgabe^.Farbwechsel := not ausgabe^.Farbwechsel;
  DefWndProc(Msg);
end;


{PROCEDURE Debug1(message:shortstring) ;
VAR str: PChar;
BEGIN
  IF Debug_Nr<10 THEN
    BEGIN
      message:=chr(49+debug_nr)+'.)'+message;
      Debug_Nr:=Debug_Nr+1;
      StrPCopy(@str, message);
      messageBeep(0);
			IF messagedlg(Debughandle,@str,'Debug-Info:',mb_yesno) = id_yes
      then messagedlg(Debughandle,@str,'Debug-Test:',mb_ok OR mb_iconExclamation);
    END;
END;}



{**********************}
{*    TBalken_diag    *}
{**********************}

constructor TBalken_diag.Init(AParent: PWindowsObject; AName: PChar; OutPut: PBalkenEigenRec);
begin{Init}
  TDialog.Init(Aparent, Aname);

  Ausgabe := OutPut;
  varialiste := New(PComboBox, Initresource(@self, id_gr_varliste, entry));
  Bfarbe := New(PComboBox, Initresource(@Self, id_farbe, 15));
  Afarbe := New(PComboBox, Initresource(@Self, id_afarbe, 15));
  Mit_Ueberlauf.initresource(@self, id_overflow_visible);
  Farbwechsel.initresource(@self, id_changecolor);
end;{Init}

destructor TBalken_diag.Done;
begin
{ Bfarbe.done;
  Afarbe.done;{&&}

  dispose(varialiste, done);{&SB29: neu}
  dispose(bfarbe, done);
  dispose(afarbe, done);

  Mit_Ueberlauf.done;
  Farbwechsel.done;
  TDialog.Done;
end;

procedure TBalken_diag.SetUpWindow;
var 
  str1, _str: array[0..50] of Char;
  tempstring: String;
  i: Integer;
begin{SetUpWindow}
  TDialog.SetupWindow;
  {  VariablenBox(varialiste);}
  { Jetzt werden die bekannten Variablen in Combobox geschrieben : }
  {StrPCopy(_str,tempstring);}
  if (ausgabe^.variable <> '*') and (ausgabe^.variable <> '') then varialiste^.addstring(ausgabe^.variable);
  for i := 1 to Variable_MaxAnzahl do
  begin
    tempstring := VarlistFeld^.varName[i];{&CK1:Feldname geÑndert(3x)}
    if VarlistFeld^.Dimension[i] > 1 then tempstring := VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anhÑngen}
    if tempstring <> '' then
    begin
      StrPCopy(_str, tempstring);
      varialiste^.addstring(_str);
    end;
  end;

  varialiste^.setselindex(0);
  varialiste^.setselstring(ausgabe^.variable, - 1);
  for i := 1 to 50 do str1[i] := chr(0);
  tempstring := ausgabe^.Bfarbname;
  Delete(tempstring, 14,length(tempstring));
  StrPCopy(str1, tempstring);
  {  StrPCopy(str1, ausgabe^.Bfarbname);}
  SetDlgItemText(handle, id_farbe, {'black'}str1);
  for i := 1 to 50 do str1[i] := chr(0);
  tempstring := ausgabe^.Afarbname;
  Delete(tempstring, 14,length(tempstring));
  {  writeln(tempstring);}
  StrPCopy(str1, tempstring);
  {  StrPCopy(str1, ausgabe^.Afarbname);}
  SetDlgItemText(handle, id_Afarbe, {'black'}str1);
  Bfarbe^.Addstring({$ifdef usa}'black'{$else}
    {$ifdef fra}'noir'{$else}'schwarz'{$endif}{$endif});
  Bfarbe^.Addstring({$ifdef usa}'red'{$else}
    {$ifdef fra}'rouge'{$else}'rot'{$endif}{$endif});
  Bfarbe^.Addstring({$ifdef usa}'green'{$else}
    {$ifdef fra}'vert'{$else}'gr¸n'{$endif}{$endif});
  Bfarbe^.Addstring({$ifdef usa}'blue'{$else}
    {$ifdef fra}'bleu'{$else}'blau'{$endif}{$endif});
  Bfarbe^.Addstring({$ifdef usa}'yellow'{$else}
    {$ifdef fra}'jaune'{$else}'gelb'{$endif}{$endif});
  Bfarbe^.Addstring({$ifdef usa}'violet'{$else}
    {$ifdef fra}'violet'{$else}'violett'{$endif}{$endif});
  Bfarbe^.Addstring({$ifdef usa}'turquoise'{$else}
    {$ifdef fra}'turquois'{$else}'t¸rkis'{$endif}{$endif});
  Bfarbe^.Addstring({$ifdef usa}'invisible'{$else}
    {$ifdef fra}'invisible'{$else}'unsichtbar'{$endif}{$endif});
  Afarbe^.Addstring({$ifdef usa}'black'{$else}
    {$ifdef fra}'noir'{$else}'schwarz'{$endif}{$endif});
  Afarbe^.Addstring({$ifdef usa}'red'{$else}
    {$ifdef fra}'rouge'{$else}'rot'{$endif}{$endif});
  Afarbe^.Addstring({$ifdef usa}'blue'{$else}
    {$ifdef fra}'bleu'{$else}'blau'{$endif}{$endif});
  Afarbe^.Addstring({$ifdef usa}'invisible'{$else}
    {$ifdef fra}'invisible'{$else}'unsichtbar'{$endif}{$endif});
  if ausgabe^.Ausrichtung = id_vert then
  begin
    SendDlgItemMessage(handle, id_hor, bm_setcheck, 0,0);
    SendDlgItemMessage(handle, id_vert, bm_setcheck, 1,0);
  end
  else
  {IF ausgabe^.Ausrichtung = id_hor THEN}
  begin
    SendDlgItemMessage(handle, id_hor, bm_setcheck, 1,0);
    SendDlgItemMessage(handle, id_vert, bm_setcheck, 0,0);
  end;
  if ausgabe^.Mit_Ueberlauf then Mit_Ueberlauf.check;
  if ausgabe^.Farbwechsel then Farbwechsel.check;
end;{SetUpWindow}

procedure TBalken_diag.OK(var Msg: TMessage);
var 
  str: array[0..15] of Char;
  bigfarbname: String[15];
  _str: array[0..50] of Char;
begin{OK}
  {  varialiste^.gettext(ausgabe^.variable,20);}
  varialiste^.gettext(_str, 20);
  if _str[0] in [#0, #32] then strpcopy(_str, '***');{&CK7:neue Zeile}
  strcat(_str, '                       ');
  _str[20] := #0;{&CK2:StringlÑnge begrenzen!!}
  strcopy(ausgabe^.variable, _str);
  GetDlgItemText(handle, id_farbe, str, entry);
  with ausgabe^ do
  begin
    Bfarbname := StrPas(str);
    bigfarbname := big(trim(Bfarbname));
    Bfarbe := 1;
    if bigfarbname = {$ifdef usa}'BLACK'{$else}
      {$ifdef fra}'NOIR'{$else}'SCHWARZ'{$endif}{$endif} then Bfarbe := f_schwarz;
    if bigfarbname = {$ifdef usa}'RED'{$else}
      {$ifdef fra}'ROUGE'{$else}'ROT'{$endif}{$endif} then Bfarbe := f_rot;
    if bigfarbname = {$ifdef usa}'GREEN'{$else}
      {$ifdef fra }'VERT'{$else}'GR¸N'{$endif}{$endif} then Bfarbe := rgb(0,127,0);
    if bigfarbname = {$ifdef usa}'BLUE'{$else}
      {$ifdef fra}'BLEU'{$else}'BLAU'{$endif}{$endif} then Bfarbe := f_blau;
    if bigfarbname = {$ifdef usa}'YELLOW'{$else}
      {$ifdef fra}'JAUNE'{$else}'GELB'{$endif}{$endif} then Bfarbe := f_gelb;
    if bigfarbname = {$ifdef usa}'VIOLET'{$else}
      {$ifdef fra}'VIOLET'{$else}'VIOLETT'{$endif}{$endif} then Bfarbe := f_violett;
    if bigfarbname = {$ifdef usa}'TURQUOISE'{$else}
      {$ifdef fra}'TURQUOIS'{$else}'T¸RKIS'{$endif}{$endif} then Bfarbe := rgb(0,127,127);
    if bigfarbname = {$ifdef usa}'INVISIBLE'{$else}
      {$ifdef fra}'INVISIBLE'{$else}'UNSICHTBAR'{$endif}{$endif} then Bfarbe := f_weiss;
  end;
  GetDlgItemText(handle, id_afarbe, str, entry);
  with ausgabe^ do
  begin
    Afarbname := StrPas(str);
    bigfarbname := big(trim(Afarbname));
    Afarbe := 1;
    if bigfarbname = {$ifdef usa}'BLACK'{$else}
      {$ifdef fra}'NOIR'{$else}'SCHWARZ'{$endif}{$endif} then Afarbe := f_schwarz;
    if bigfarbname = {$ifdef usa}'RED'{$else}
      {$ifdef fra}'ROUGE'{$else}'ROT'{$endif}{$endif} then Afarbe := f_rot;
    if bigfarbname = {$ifdef usa}'BLUE'{$else}
      {$ifdef fra}'BLEU'{$else}'BLAU'{$endif}{$endif} then Afarbe := f_blau;
    if bigfarbname = {$ifdef usa}'INVISIBLE'{$else}
      {$ifdef fra}'INVISIBLE'{$else}'UNSICHTBAR'{$endif}{$endif} then Afarbe := f_weiss;
  end;
  if Boolean(SendDlgItemMessage(handle, id_hor, bm_getcheck, 0,0)) then ausgabe^.Ausrichtung := id_hor;
  if Boolean(SendDlgItemMessage(handle, id_vert, bm_getcheck, 1,0)) then ausgabe^.Ausrichtung := id_vert;
  TDialog.OK(Msg);
end;{OK}

procedure TBalken_diag.Hilfe(var Msg: TMessage);
begin{hilfe}
  CallHilfe(handle, 201);
end;{hilfe}

constructor TBalken.Load(var S: TStream);
begin
  Telement.load(S);
  if not (altes_Pakma_Format) then s.Read(aus_var, sizeof(aus_var))
  else
  begin
    s.Read(aus_var.Name, sizeof(aus_var.Name));
    s.Read(aus_var.nummer, sizeof(aus_var.nummer));
  end;
  s.Read(eigen, sizeof(eigen));
  {s_s^.st.ybez:='*';   {&&: nur nîtig, da bisher schlecht abgespeichert}
  {e_s^.st.ybez:='*';   {&&: wieder lîschen, wenn Referenzen eingetragen werden}
  aus_var.nummer := varnum(aus_var.Name);
  aus_var.zeiger_auf_wert := NIL;
  typ := ed_Balken;
end;

procedure TBalken.Store(var S: TStream);
begin
  TElement.store(s);
  s.Write(Aus_var, sizeof(aus_var));
  s.Write(eigen, sizeof(eigen));
end;

