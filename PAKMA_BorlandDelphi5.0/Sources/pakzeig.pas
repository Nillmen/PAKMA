{************************************************
 *             P A K M A  für Windows           *
 *                                              *
 *               Unit PAKZEIG                   *
 ************************************************

 Diese Unit stellt das Objekt Zeigerinstrument zur Verfügung
}

{&SB29: belegten Arbeitsspeicher wieder freigeben}

{&CK1:  Variablenliste wird jetzt aus VarlistFeld^ statt Feld^ ausgelesen}


unit pakzeig;

interface

uses wintypes, winprocs, elemente, msutils, forms, controls, sysutils,
  pakconst, pakglob, pakobj, graphics;

type
  winkelfeld = array[30..150] of Smallint;




  PZeigerEigenRec = ^TZeigerEigenRec;
  TZeigerEigenRec = record
    variable: array[0..20] of Char;
  end;


  PZeiger = ^Tzeiger;
  TZeiger = object(TBasisAusgabe)
    aus_var: TVarBezug;
    eigen: TZeigerEigenRec;
    xc, yc: Integer;
    sinus_l, cosinus_l: winkelfeld;
    altwert: Real48;
    constructor INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
    procedure Zeichnen(DC: HDC); virtual;
    procedure Loeschen(DC: HDC); virtual;
    procedure Zeichne_Animation(DC: HDC); virtual;
    function Eigenschaften(Ap: TForm): Boolean; virtual;
    procedure AusgabeInit; virtual;
    procedure set_data;
    function _sin(x: Integer): Integer;
    function _cos(x: Integer): Integer;
    procedure DrawScale(PaintDC: HDC);
    procedure DrawGauge(PaintDC: HDC);

    procedure Element_Kopieren(var P: PElement); virtual;

  end;


implementation

uses fezeiger,fdebug, pakmain, fpakout;

{**********************}
{*  Zeigerinstrument  *}
{**********************}

constructor TZeiger.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
var 
  i: Integer;
begin
  Telement.Init(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  typ := ed_ZeigerInstrument;
{ eigen.feldgroesse := 5;
 eigen.nachkomma   := 2;
 eigen.formatTyp   := BezZahl;
 strcopy(eigen.einheit,'');
 strcopy(eigen.kommentar,''); }
  { with eigen do for i:= 1 to 20 do variable[i]:=' ';}
  set_data;
  aus_var.Name := '';
  in_hintergrund_zeichnen := False;
  { altwert:=0;}
end;

function Tzeiger.Eigenschaften(Ap: TForm): Boolean;
var 
  tempstring, line: String;
  i: Integer;
  Source: textfile;
begin
	Pakmaform.AusschneidenFenster := nil;
  if Pakmaform.VerschiebenListe <> nil then Dispose(Pakmaform.VerschiebenListe, Done);
  Pakmaform.VerschiebenListe := nil;
  Eigenschaften := False;

  dlg_zeigerinstrument.cid_gr_varliste.items.Clear;
(*  if aus_var.name<>'' then
  begin
  tempstring:=aus_var.name;
  delete(tempstring,19,length(tempstring));
  dlg_zeigerinstrument.cid_gr_varliste.items.add(tempstring);
  end;
   for i:=1 to Variable_MaxAnzahl do
     begin
     tempstring := VarlistFeld^.varName[i];     {&CK1:Feldname ge„ndert (3x)}
     if VarlistFeld^.Dimension[i]>1 then tempstring:=VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anh„ngen}
     if tempstring <> '' then dlg_zeigerinstrument.cid_gr_varliste.items.add(tempstring);
     end;
	dlg_zeigerinstrument.cid_gr_varliste.itemindex:=0;*)

  assignfile(Source, range_wrkfile);
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then
  begin
    readln(Source, line);
    while not EOF(Source) do
    begin
      readln(Source, line);
			dlg_zeigerinstrument.cid_gr_varliste.items.add(GetOnlyVarName(COPY(line, 1,entry)));
		end;
		closefile(Source);
	end;
	if dlg_zeigerinstrument.cid_gr_varliste.Items.IndexOf(getonlyvarname(eigen.variable)) >= 0 then dlg_zeigerinstrument.cid_gr_varliste.Text := GetOnlyVarArray(eigen.variable)
	else dlg_zeigerinstrument.cid_gr_varliste.Text := '[ konstant ]=1';

	dlg_zeigerinstrument.ename.Text := Name;
	dlg_zeigerinstrument.element := @self;
	if dlg_zeigerinstrument.showmodal = mrOk then
	begin
		Name := dlg_zeigerinstrument.ename.Text;
		if dlg_zeigerinstrument.cid_gr_varliste.Text = '[ konstant ]=1' then strpcopy(eigen.variable, '')
		else strpcopy(eigen.variable, dlg_zeigerinstrument.cid_gr_varliste.Text);
    aus_var.Name := eigen.variable;
    aus_var.Name := trim(aus_var.Name);
    aus_var.nummer := varnum(aus_var.Name);
    eigenschaften := True;
  end;
end;

procedure TZeiger.Zeichnen(DC: HDC);
var 
  pin, altpin: HBrush;
  stift, altstift: HPen;
begin{loeschen}
  pin := Getstockobject(black_brush);
  stift := GetStockobject(black_pen);
  altpin := selectobject(DC, pin);
  altstift := selectobject(DC, stift);
  settextcolor(dc, f_schwarz);
  Set_Data;
	DrawScale(DC);
  DrawGauge(DC);
  if markiert then zeichne_marken(DC);
  Selectobject(DC, altpin);
  Selectobject(DC, altstift);
  if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;

procedure TZeiger.Loeschen(DC: HDC);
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


procedure TZeiger.Zeichne_Animation(DC: HDC);
var 
  zwischen_org, echtwert: Real48;
  pin, altpin: HBrush;
  stift, altstift: HPen;
begin{loeschen}
  pin := Getstockobject(black_brush);
  stift := GetStockobject(black_pen);
  altpin := selectobject(DC, pin);
  altstift := selectobject(DC, stift);
  settextcolor(dc, f_schwarz);
  zwischen_org := varvalue[aus_var.nummer];
  echtwert := Feld^.ArrayValue_by_Name(aus_var.Name);

  varvalue[aus_var.nummer] := altwert;
  DrawGauge(DC);
  varvalue[aus_var.nummer] := echtwert;
  DrawGauge(DC);
  altwert := echtwert;{varvalue[aus_var.nummer];}
  varvalue[aus_var.nummer] := zwischen_org;
  Selectobject(DC, altpin);
  Selectobject(DC, altstift);
end;

procedure TZeiger.AusgabeInit;
begin{AusgabeInit}
  TElement.AusgabeInit;
  aus_var.nummer := varnum(aus_var.Name);
  Set_Data;
end;{AusgabeInit}


procedure Tzeiger.set_data;
var 
  c, laengex, laengey,
  Hoehe, Breite: Integer;
begin
  breite := endpos.x - startpos.x;
  hoehe := endpos.y - startpos.y - 20;
  xc := startpos.x + (breite div 2);
  yc := endpos.y;
  {yc:= startpos.y + trunc(Hoehe*0.9);}
  laengex := trunc(Breite / 3);
  laengey := trunc(Hoehe / 1.1);
  for c := 30 to 150 do
  begin
    sinus_l[c] := trunc(sin(c * Pi / 180) * laengey);
    cosinus_l[c] := trunc(cos(c * Pi / 180) * laengex);
  end;
end;

function Tzeiger._sin(x: Integer): Integer;
begin
  if x in [30..150] then _sin := sinus_l[x]
  else _sin := 0;
end;

function Tzeiger._cos(x: Integer): Integer;
begin
  if x in [30..150] then _cos := cosinus_l[x]
  else _cos := 0;
end;

procedure TZeiger.drawscale(PaintDC: HDC);
var
  c: Integer;
  x, y, l: Integer;
  angle: Integer;
  st: shortstring;
  s: array[0..20] of Char;
  n: word;
  tempmin, tempmax: real48;
begin
  SetTextAlign(PaintDC, ta_center);
  c := 30;
  repeat
    x := xc + _cos(c);
    y := yc-_sin(c);
    ellipse(PaintDC, x - 2, y - 2, x + 2, y + 2);
    c := c + 20;
  until c > 150;
  {  IF aus_var.nummer>0 THEN}
  begin
  	loaddata(trim(aus_var.Name), n, st, tempmin, tempmax);
    st := trim(st);
    if st = '' then st := getonlyvarname(aus_var.Name);
		{    writeln('aus_var.name: ',aus_var.name,'>')};
		StrPCopy(s, st);
		SetTextAlign(PaintDC, TA_CENTER);
		TextOut(PaintDC, xc, yc - 50, s, length(st));

		if (tempmin<>0) and (tempmax<>0) then Textout(PaintDC, trunc(xc + _cos(30+round(120*abs(tempmax/(tempmax-tempmin)))) * 1.1), trunc(yc-20-_sin(30+round(120*abs(tempmax/(tempmax-tempmin)))) * 1.1), '0', 1);

    {Variablenbezeichnung wird nicht mit ausgegeben ! }
{ StrPCopy(s, varbez);
    TextOut(PaintDC, xc, yc-30, s, length(varbez));}

    str(tempmax: 2: 2, st);{&SB126: geändert}

    strPCopy(s, st);
    SetTextAlign(PaintDC, TA_LEFT);
    Textout(PaintDC, trunc(xc + _cos(30) * 1.1), trunc(yc-20-_sin(30) * 1.1), s, length(st));

    str(tempmin: 2: 2, st);{&SB126: geändert}

    strPCopy(s, st);
    SetTextAlign(PaintDC, TA_RIGHT);
    Textout(PaintDC, trunc(xc + _cos(150) * 1.1), trunc(yc-20-_sin(150) * 1.1), s, length(st));
  end;
  {  DrawGauge(PaintDC);}
  altwert := varvalue[aus_var.nummer];
end;

procedure TZeiger.DrawGauge(PaintDC: HDC);
var 
  x, y, l: Integer;
  angle: Integer;
  SaveROP: Integer;
  wert: Real48;
begin
  if (aus_var.nummer > 0) and (varvalue[aus_var.nummer] >= varliste^.min[aus_var.nummer]){&SB126: geändert} and (varvalue[aus_var.nummer] <= varliste^.max[aus_var.nummer]) then

  begin
    SaveROP := SetROP2(PaintDC, r2_NotXORPen);

    wert := (varliste^.max[aus_var.nummer] - varliste^.min[aus_var.nummer]);{&SB126: geändert}

    if wert > 0 then angle := 150 - trunc((120 * (varvalue[aus_var.nummer] - varliste^.min[aus_var.nummer])){&SB126: geändert}
        / wert)
    else angle := 150;
    y := yc-_sin(angle);
    x := xc + _cos(angle);
    MoveTo(PaintDC, xc, yc);
    lineTo(PaintDC, x, y);
    SetROP2(PaintDC, SaveROP);
  end;
end;

{%PK neu}
procedure TZeiger.Element_Kopieren(var P: PElement);
var 
  Elem: PZeiger;
begin
  Elem := new(PZeiger, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  Elem^.aus_var := aus_var;
  Elem^.set_data;

  P := Elem;
end;


end.type
  PZeiger_diag = ^TZeiger_diag;
  TZeiger_diag = object(Tdialog)
    ausgabe: TVarBezug;
    varialiste: PCombobox;
    constructor Init(AParent: PWindowsObject; AName: PChar; OutPut: TVarBezug);
    destructor done; virtual;{&SB29: neu}
    procedure SetUpWindow; virtual;
    procedure OK(var Msg: TMessage); virtual id_first + id_ok;
    procedure Hilfe(var Msg: TMessage); virtual id_first + IDHelp;
  end;

  {**********************}
  {*    TZeiger_diag    *}
  {**********************}

constructor TZeiger_diag.Init(AParent: PWindowsObject; AName: PChar; OutPut: TVarBezug);
begin{Init}
  TDialog.Init(Aparent, Aname);
  Ausgabe := OutPut;
  varialiste := New(PComboBox, Initresource(@self, id_gr_varliste, entry));
end;{Init}

destructor tzeiger_diag.done;{&SB29: neu}
begin
  dispose(varialiste, done);
  tdialog.done;
end;

procedure TZeiger_diag.SetUpWindow;
var 
  _str: array[0..50] of Char;
  tempstring: String;
  i: Integer;
begin{SetUpWindow}
  TDialog.SetupWindow;
  if ausgabe.Name <> '' then
  begin
    tempstring := ausgabe.Name;
    Delete(tempstring, 19,length(tempstring));
    StrPCopy(_str, tempstring);
    {  StrPCopy(_str,ausgabe.name);}
    varialiste^.addstring(_str);
  end;

  {  VariablenBox(varialiste);}
  { Jetzt werden die bekannten Variablen in Combobox geschrieben : }
  for i := 1 to Variable_MaxAnzahl do
  begin
    tempstring := VarlistFeld^.varName[i];{&CK1:Feldname ge„ndert (3x)}
    if VarlistFeld^.Dimension[i] > 1 then tempstring := VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anh„ngen}
    if tempstring <> '' then
    begin
      StrPCopy(_str, tempstring);
      varialiste^.addstring(_str);
    end;
  end;

  varialiste^.setselindex(0);
  {  StrPCopy(_str,ausgabe.name);}
  tempstring := ausgabe.Name;
  Delete(tempstring, 19,length(tempstring));
  StrPCopy(_str, tempstring);
  varialiste^.setselstring(_str, - 1);
end;{SetUpWindow}

procedure TZeiger_diag.OK(var Msg: TMessage);
var 
  _str: array[0..20] of Char;
begin{OK}
  varialiste^.gettext(_str, 20);
  ausgabe.Name := strpas(_str);

  {  writeln('ausgabe^.variable: ',ausgabe^.variable,'>');}
  TDialog.OK(Msg);
end;{OK}

procedure TZeiger_diag.Hilfe(var Msg: TMessage);
begin{hilfe}
  CallHilfe(handle, 201);
end;{hilfe}

constructor TZeiger.Load(var S: TStream);
begin
  Telement.load(S);
  if not (altes_Pakma_Format) then s.Read(aus_var, sizeof(aus_var))
  else
  begin
    s.Read(aus_var.Name, sizeof(aus_var.Name));
    s.Read(aus_var.nummer, sizeof(aus_var.nummer));
  end;
  s.Read(eigen, sizeof(eigen));
  aus_var.zeiger_auf_wert := NIL;
  typ := ed_ZeigerInstrument;
end;

procedure TZeiger.Store(var S: TStream);
begin
  TElement.store(s);
  s.Write(Aus_var, sizeof(aus_var));
  s.Write(eigen, sizeof(eigen));
end;

