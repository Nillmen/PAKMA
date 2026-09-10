unit anielemuebersicht;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Grids, Buttons, fpakout, Menus, feigengraph;

type
  Tanimationselementeuebersichtform = class(TForm)
    sgelemente: TStringGrid;
    lausgabefenster: TLabel;
    beigenschaften: TSpeedButton;
    bhinter: TSpeedButton;
    bvor: TSpeedButton;
    bstempeln: TSpeedButton;
    csortiertnach: TComboBox;
    Label1: TLabel;
    procedure FormResize(Sender: TObject);
    procedure FormShow(Sender: TObject);
    procedure FormCreate(Sender: TObject);
    procedure sgelementeSelectCell(Sender: TObject; ACol, ARow: Integer;
      var CanSelect: Boolean);
    procedure beigenschaftenClick(Sender: TObject);
    procedure bstempelnClick(Sender: TObject);
    procedure bhinterClick(Sender: TObject);
    procedure bvorClick(Sender: TObject);
    procedure sgelementeDblClick(Sender: TObject);
    procedure csortiertnachChange(Sender: TObject);
    procedure FormHide(Sender: TObject);
    procedure sgelementeMouseDown(Sender: TObject; Button: TMouseButton;
      Shift: TShiftState; X, Y: Integer);
  private
    fenster: tgedit;
    nicht_update, position_gesetzt: Boolean;
    { Private-Deklarationen }
  public
    procedure update;
    procedure selectelement;
    { Public-Deklarationen }
  end;

var
  animationselementeuebersichtform: Tanimationselementeuebersichtform;

implementation

uses pakmain, msutils, elemente, relem, fneueelemente;

{$R *.DFM}

procedure Tanimationselementeuebersichtform.FormResize(Sender: TObject);
begin
	sgelemente.colwidths[1] := round((sgelemente.ClientWidth - 5 - sgelemente.colwidths[0] - sgelemente.colwidths[3] - sgelemente.colwidths[4])/2);
	sgelemente.colwidths[2] := sgelemente.ClientWidth - 5 - sgelemente.colwidths[0] - sgelemente.colwidths[1] - sgelemente.colwidths[3] - sgelemente.colwidths[4];
end;

procedure Tanimationselementeuebersichtform.FormShow(Sender: TObject);
begin
  if not position_gesetzt then
  begin
    position_gesetzt := True;
    left := pakmaform.left + pakmaform.Width - Width - 4;
    top := pakmaform.top + pakmaform.Height - pakmaform.clientheight + pakmaform.StatusBar.Height + 6;
  end;
  nicht_update := False;
  update;
  NeueElementeform.bUebersicht.Down := True;
end;

procedure Tanimationselementeuebersichtform.update;
var
  zaehlerx, zaehlery: Longint;
  gridrect: tgridrect;
  liste: TStringList;
  procedure fuege_element_hinzu(zeile, nr: Longint);
  begin
    sgelemente.Cells[0,zeile + 1] := getelementtypnameFromElement(pelement(fenster.liste.items[nr]));
    sgelemente.Cells[1,zeile + 1] := pelement(fenster.liste.items[nr]).Name;
    sgelemente.Cells[2,zeile + 1] := PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.items[nr]).Ebene]).Daten.Name;
    if pelement(fenster.liste.items[nr]).typ < ed_ausgabe then
    begin
      sgelemente.Cells[3,zeile + 1] := getverbindungstypname(pelement(fenster.liste.items[nr]).s_s.st.typ);
      if pelement(fenster.liste.items[nr]).typ = ed_vektor_reihe then sgelemente.Cells[4,nr + 1] := getverbindungstypname(pvektor_reihe(fenster.liste.items[nr]).es_s.st.typ)
      else sgelemente.Cells[4,zeile + 1] := getverbindungstypname(pelement(fenster.liste.items[nr]).e_s.st.typ);
    end
    else
    begin
      sgelemente.Cells[3,zeile + 1] := '-';
      sgelemente.Cells[4,zeile + 1] := '-';
    end;
  end;
begin
  if pakmaform.alttopausgabe <> -1 then
  begin
    nicht_update := True;
    gridrect.left := 0;
    gridrect.top := 1;
    gridrect.right := sgelemente.colcount - 1;
    gridrect.bottom := 1;
    sgelemente.selection := gridrect;
    fenster := tgedit(pakmaform.ausgaben.items[pakmaform.alttopausgabe]);
    lausgabefenster.Caption := 'Ausgabefenster: ' + fenster.titel;
    for zaehlerx := 0 to sgelemente.colcount - 1 do for zaehlery := 1 to sgelemente.rowcount - 1 do sgelemente.cells[zaehlerx, zaehlery] := '';
    sgelemente.rowcount := fenster.liste.Count + 1;
    sgelemente.Enabled := sgelemente.rowcount > 1;
    if sgelemente.rowcount > 1 then sgelemente.FixedRows := 1;
    beigenschaften.Enabled := fenster.liste.Count > 0;
    bstempeln.Enabled := fenster.liste.Count > 0;
    bhinter.Enabled := fenster.liste.Count > 1;
    bvor.Enabled := fenster.liste.Count > 1;
    case csortiertnach.ItemIndex of
			0: for zaehlery := 0 to fenster.liste.Count - 1 do fuege_element_hinzu(zaehlery, zaehlery);
      1:
      begin
        liste := TStringList.Create;
        for zaehlery := 0 to fenster.liste.Count - 1 do liste.Add(getelementtypnameFromElement(pelement(fenster.liste.items[zaehlery])) + '||' + stri(zaehlery));
        liste.Sort;
        for zaehlery := 0 to liste.Count - 1 do fuege_element_hinzu(zaehlery, vali(wertx('||', liste[zaehlery], 2)));
        liste.Free;
      end;
      2:
      begin
        liste := TStringList.Create;
        for zaehlery := 0 to fenster.liste.Count - 1 do liste.Add(pelement(fenster.liste.items[zaehlery]).Name + '||' + stri(zaehlery));
        liste.Sort;
        for zaehlery := 0 to liste.Count - 1 do fuege_element_hinzu(zaehlery, vali(wertx('||', liste[zaehlery], 2)));
        liste.Free;
      end;
      3:
      begin
        liste := TStringList.Create;
        for zaehlery := 0 to fenster.liste.Count - 1 do liste.Add(Pebene(Fenster.Ebenen.Items[PElement(fenster.liste.items[zaehlery]).Ebene]).Daten.Name + '||' + stri(zaehlery));
        liste.Sort;
        for zaehlery := 0 to liste.Count - 1 do fuege_element_hinzu(zaehlery, vali(wertx('||', liste[zaehlery], 2)));
        liste.Free;
      end;
    end;
    nicht_update := False;
    selectelement;
    formresize(self);
  end
  else
  begin
    gridrect.left := 0;
    gridrect.top := -1;
    gridrect.right := sgelemente.colcount - 1;
		gridrect.bottom := -1;
    sgelemente.selection := gridrect;
    beigenschaften.Enabled := False;
    bstempeln.Enabled := False;
    bhinter.Enabled := False;
    bvor.Enabled := False;
    if pakmaform.ausgaben.Count = 0 then hide;
  end;
	Enabled := (Pakmaform.Sperre_Eingaben = seKeine) and not grapheneigenschaftenform.showing;
end;

procedure Tanimationselementeuebersichtform.selectelement;
var
  zaehler, zaehler2, elementnr: Longint;
  gridrect: tgridrect;
begin
  if (pakmaform.alttopausgabe <> -1) and not nicht_update then
  begin
    gridrect.left := 0;
    gridrect.top := -1;
    gridrect.right := sgelemente.colcount - 1;
    gridrect.bottom := -1;
		for zaehler := 0 to fenster.liste.Count - 1 do if pelement(fenster.liste.at(zaehler)).markiert then
      begin
        elementnr := zaehler;
        for zaehler2 := 1 to sgelemente.rowcount - 1 do if pelement(fenster.liste.at(zaehler)).Name = sgelemente.Cells[1,zaehler2] then
          begin
            gridrect.top := zaehler2;
						gridrect.bottom := gridrect.top;
            break;
          end;
        break;
      end;
    beigenschaften.Enabled := gridrect.top <> -1;
    bstempeln.Enabled := gridrect.top <> -1;
    bhinter.Enabled := gridrect.top <> -1;
    bvor.Enabled := gridrect.top <> -1;
    if gridrect.top <> -1 then
    begin
      if gridrect.top < sgelemente.toprow then sgelemente.toprow := gridrect.top;
      if gridrect.top >= sgelemente.toprow + sgelemente.VisibleRowCount then sgelemente.toprow := gridrect.top - sgelemente.visiblerowcount + 1;
			beigenschaften.enabled := PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.at(elementnr)).Ebene]).Daten.Sichtbar;
      bstempeln.Enabled := (pelement(fenster.liste.at(elementnr)).typ < ed_ausgabe) and PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.at(elementnr)).Ebene]).Daten.Sichtbar;
      bstempeln.down := pelement(fenster.liste.at(elementnr)).stempeln;
      bhinter.Enabled := (elementnr > 0) and PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.at(elementnr)).Ebene]).Daten.Sichtbar;
      bvor.Enabled := (elementnr < sgelemente.RowCount - 2) and PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.at(elementnr)).Ebene]).Daten.Sichtbar;
			if PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.at(elementnr)).Ebene]).Daten.Sichtbar then fenster.neu := pelement(fenster.liste.at(elementnr)) else fenster.neu := NIL;
    end;
    sgelemente.selection := gridrect;
  end;
end;

procedure Tanimationselementeuebersichtform.FormCreate(Sender: TObject);
begin
	sgelemente.ColWidths[0] := 76;
	sgelemente.ColWidths[3] := 60;
	sgelemente.ColWidths[4] := 60;
	sgelemente.cells[0,0] := 'Typ';
	sgelemente.cells[1,0] := 'Name';
	sgelemente.cells[2,0] := 'Gruppe';
	sgelemente.cells[3,0] := 'P1';
	sgelemente.cells[4,0] := 'P2';
	csortiertnach.ItemIndex := 1;
end;

procedure Tanimationselementeuebersichtform.sgelementeSelectCell(Sender: TObject; ACol, ARow: Integer; var CanSelect: Boolean);
var
  zaehler, elementnr: Longint;
begin
	if (pakmaform.alttopausgabe <> -1) and (sgelemente.selection.top > 0) and not nicht_update then
	begin
		for zaehler := 0 to fenster.liste.Count - 1 do
		begin
			pelement(fenster.liste.items[zaehler]).markiert_false;
			if pelement(fenster.liste.items[zaehler]).Name = sgelemente.cells[1,arow] then
			begin
				elementnr := zaehler;
				if PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.items[zaehler]).Ebene]).Daten.Sichtbar then fenster.neu := pelement(fenster.liste.items[zaehler]) else fenster.neu := NIL;
				pelement(fenster.liste.items[zaehler]).markiert := True;
			end;
		end;
		fenster.neu_zeichnen;
		beigenschaften.enabled := PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.items[elementnr]).Ebene]).Daten.Sichtbar;
		bstempeln.Enabled := (pelement(fenster.liste.items[elementnr]).typ < ed_ausgabe) and PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.items[elementnr]).Ebene]).Daten.Sichtbar;
		bstempeln.Down := pelement(fenster.liste.items[elementnr]).stempeln;
		bhinter.Enabled := (elementnr > 0) and PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.items[elementnr]).Ebene]).Daten.Sichtbar;
		bvor.Enabled := (elementnr < sgelemente.RowCount - 2) and PEbene(Fenster.Ebenen.Items[pelement(fenster.liste.items[elementnr]).Ebene]).Daten.Sichtbar;
	end;
	Pakmaform.UpdateMenuItems(Self);
end;

procedure Tanimationselementeuebersichtform.beigenschaftenClick(Sender: TObject);
begin
  fenster.pmeigenschaftenclick(self);
end;

procedure Tanimationselementeuebersichtform.bstempelnClick(Sender: TObject);
begin
  fenster.neu.stempeln := not fenster.neu.stempeln;
  selectelement;
end;

procedure Tanimationselementeuebersichtform.bhinterClick(Sender: TObject);
begin
	fenster.pmnachhintenclick(self);
end;

procedure Tanimationselementeuebersichtform.bvorClick(Sender: TObject);
begin
  fenster.pmnachvorneclick(self);
end;

procedure Tanimationselementeuebersichtform.sgelementeDblClick(Sender: TObject);
begin
  if beigenschaften.Enabled then beigenschaftenclick(self);
end;

procedure Tanimationselementeuebersichtform.csortiertnachChange(Sender: TObject);
begin
  update;
end;

procedure Tanimationselementeuebersichtform.FormHide(Sender: TObject);
begin
	NeueElementeform.bUebersicht.Down := False;
end;

procedure Tanimationselementeuebersichtform.sgelementeMouseDown(
	Sender: TObject; Button: TMouseButton; Shift: TShiftState; X,
	Y: Integer);
var newpoint: TPoint;
		ACol, ARow: Integer;
		GridRect: TGridRect;
		CanSelect: Boolean;
begin
	sgElemente.MouseToCell(X, Y, ACol, ARow);
	if (Button = mbRight) and (ARow > 0) then
	begin
		GridRect.Left := 0;
		GridRect.Top := ARow;
		GridRect.Right := 4;
		GridRect.Bottom := ARow;
		sgElemente.Selection := GridRect;
		CanSelect := True;
		sgelementeSelectCell(Sender, ACol, ARow, CanSelect);
		newpoint := clienttoscreen(point(x, y));
		Fenster.popelemente.popup(newpoint.x, newpoint.y + sgElemente.Top);
	end;
end;

end.
