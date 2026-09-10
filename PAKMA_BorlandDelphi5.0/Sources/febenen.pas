unit febenen;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  Buttons, StdCtrls, CheckLst, ExtCtrls, Menus;

type
  Tebenenform = class(TForm)
    bneueebene: TSpeedButton;
    bebeneloeschen: TSpeedButton;
    cebenen: TCheckListBox;
    bneuegruppe: TSpeedButton;
    bgruppeloeschen: TSpeedButton;
    Label1: TLabel;
    cebenengruppe: TComboBox;
    Bevel1: TBevel;
    bgruppeaendern: TSpeedButton;
    bGesamteEbeneMarkieren: TSpeedButton;
    bEbeneHoch: TSpeedButton;
    bEbeneRunter: TSpeedButton;
    eEbene: TEdit;
    bEbenenGruppeHoch: TSpeedButton;
    bEbenenGruppeRunter: TSpeedButton;
    procedure FormShow(Sender: TObject);
    procedure FormCreate(Sender: TObject);
    procedure cebenengruppeChange(Sender: TObject);
    procedure cebenenClick(Sender: TObject);
    procedure bneueebeneClick(Sender: TObject);
    procedure bebeneloeschenClick(Sender: TObject);
    procedure bgruppeloeschenClick(Sender: TObject);
    procedure bneuegruppeClick(Sender: TObject);
    procedure cebenengruppeClick(Sender: TObject);
    procedure bgruppeaendernClick(Sender: TObject);
    procedure cebenenClickCheck(Sender: TObject);
    procedure bEbeneHochClick(Sender: TObject);
    procedure bEbeneRunterClick(Sender: TObject);
    procedure cebenenDblClick(Sender: TObject);
    procedure cebenengruppeKeyDown(Sender: TObject; var Key: Word;
      Shift: TShiftState);
    procedure eEbeneKeyDown(Sender: TObject; var Key: Word;
      Shift: TShiftState);
    procedure cebenenKeyDown(Sender: TObject; var Key: Word;
      Shift: TShiftState);
    procedure FormResize(Sender: TObject);
    procedure eEbeneKeyUp(Sender: TObject; var Key: Word;
      Shift: TShiftState);
    procedure cebenengruppeDropDown(Sender: TObject);
    procedure bEbenenGruppeHochClick(Sender: TObject);
    procedure bEbenenGruppeRunterClick(Sender: TObject);
    procedure FormKeyPress(Sender: TObject; var Key: Char);
  private
    altergruppenname: String;
    ebenenwahl_geaendert, position_gesetzt, NichtUpdate: Boolean;
    procedure Zeichne_Ausgabefenster;
    procedure cEbenenGruppeChangeInternal;
    { Private-Deklarationen }
  public
    procedure Update;
    { Public-Deklarationen }
  end;

var
  ebenenform: Tebenenform;

implementation

uses pakmain, febenengruppen, msutils, fpakout, elemente, fneueelemente, pakglob, pakgraf,
  anielemuebersicht;

{$R *.DFM}

procedure TEbenenform.Zeichne_Ausgabefenster;
var
	Zaehler, Zaehler2: Integer;
	altForce_Update_Chart: Boolean;

	procedure Zeichne_Element(Teil: PElement; Fenster: TGEdit);
	begin
		if not PEbene(Fenster.Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then	exit;
		if teil^.typ = ed_schieber then
		begin
			teil^.zeichnen(Fenster.animations_dc);
		end
		else if teil^.typ <> ed_graph then
		begin
			if teil.in_hintergrund_zeichnen and (teil^.typ <= ed_ausgabe) then teil^.zeichnen(Fenster.hintergrund_dc);
		end;
	end;

	procedure Zeichne_Graph(Teil: PElement; Fenster: TGEdit);
	begin
		if not PEbene(Fenster.Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then	exit;
		if teil^.typ = ed_graph then
		begin
			PGrafenFenster(Teil).First := True;
			teil^.zeichnen(Fenster.hintergrund_dc);
			if Force_Update_Chart then PGrafenFenster(Teil).Update_Chart(Fenster.hintergrund_dc, false);
		end;
	end;

begin
	if Pakmaform.AltTopAusgabe = -1 then exit;
	altForce_Update_Chart := Force_Update_Chart;
	Force_Update_Chart := pakmaform.mgraphendatenimmeraktualisieren.checked and (hkern <> 0);
	Zaehler := Pakmaform.AltTopAusgabe;
	begin
		TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Loesche_Zwischenspeicherbild(TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Hintergrund_Canvas, True);
		if HKern <> 0 then
		begin
			for Zaehler2 := 0 to TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Count - 1 do
				Zeichne_Element(PElement(TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Items[Zaehler2]), TGedit(Pakmaform.Ausgaben.Items[Zaehler]));
			for Zaehler2 := 0 to TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Count - 1 do
				Zeichne_Graph(PElement(TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Items[Zaehler2]), TGedit(Pakmaform.Ausgaben.Items[Zaehler]));
		end
		else for Zaehler2 := 0 to TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Count - 1 do
			if not PEbene(TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Ebenen.Items[PElement(TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Items[Zaehler2]).Ebene]).Daten.Sichtbar then
				PElement(TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Items[Zaehler2]).Markiert_False;
		TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Nicht_Paint := False;
		TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Neu_Zeichnen;
		TGedit(Pakmaform.Ausgaben.Items[Zaehler]).UpdateMenu(False);
	end;
	Force_Update_Chart := altForce_Update_Chart;
	NeueElementeform.Update;
end;

procedure Tebenenform.FormShow(Sender: TObject);
begin
	Update;
	if not position_gesetzt then
  begin
    position_gesetzt := True;
(*    if ebenengruppenform.showing then
    begin
      if pakmaform.left + pakmaform.Width - Width - 4 >= ebenengruppenform.left + ebenengruppenform.Width then left := pakmaform.left + pakmaform.Width - Width - 4
      else left := maximum(0,ebenengruppenform.left - Width);
    end
		else*) left := pakmaform.left + pakmaform.Width - Width - 4;
    top := pakmaform.top + pakmaform.Height - pakmaform.StatusBar.Height - 4 - Height;
  end;
end;

procedure Tebenenform.FormCreate(Sender: TObject);
begin
  Ebenenform.Update;
  ebenenwahl_geaendert := False;
  altergruppenname := cebenengruppe.items[0];
end;

procedure TEbenenform.cEbenenGruppeChangeInternal;
begin
  bgruppeaendern.Enabled := ebenenwahl_geaendert;
  bgruppeloeschen.Enabled := (cebenengruppe.items.Count > 1);// and (cebenengruppe.Items.indexof(cebenengruppe.Text) <> -1);
  bEbenenGruppeHoch.Enabled :=  TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe > 0;
  bEbenenGruppeRunter.Enabled := TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe < cebenenGruppe.items.Count - 1;
  Pakmaform.bEbenenGruppeHoch.Enabled := bEbenenGruppeHoch.Enabled;
  Pakmaform.bEbenenGruppeRunter.Enabled := bEbenenGruppeRunter.Enabled;
end;

procedure Tebenenform.cebenengruppeChange(Sender: TObject);
begin
	cEbenenGruppeChangeInternal;
  if Pakmaform.AltTopAusgabe = -1 then exit;
  if Pakmaform.Entwicklungsmodus then Glob_Changed := True;
  AlterGruppenName := cEbenenGruppe.Text;
	PEbenenGruppe(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Items[TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe]).Daten.Name := AlterGruppenName;
end;

procedure Tebenenform.cebenenClick(Sender: TObject);
begin
	if CloseAll then exit;
	if Pakmaform.Entwicklungsmodus and (sender <> nil) then Glob_Changed := True;
	eEbene.Visible := False;
  bEbeneHoch.Enabled := cebenen.ItemIndex > 0;
  bEbeneRunter.Enabled := cebenen.ItemIndex < cebenen.items.Count - 1;
  Caption := cebenen.Items[cebenen.ItemIndex];
  TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).AktiveEbene := cEbenen.ItemIndex;
  Pakmaform.SetzeTitel;
  Pakmaform.UpdateMenuItems(Self);
  NeueElementeform.Update;
end;

procedure Tebenenform.bneueebeneClick(Sender: TObject);
var
  zaehler, nummer: Longint;
  exists: Boolean;
begin
	if CloseAll then Exit;
	if Pakmaform.Entwicklungsmodus then Glob_Changed := True;
  nummer := 0;
  repeat
    inc(nummer);
    exists := False;
		for zaehler := 0 to cebenen.items.Count - 1 do if cebenen.items.IndexOf('Neue Gruppe ' + stri(nummer)) <> -1 then exists := True;
  until not exists;
  cebenen.items.add('Neue Gruppe ' + stri(nummer));
  TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).Ebenen.Insert(new(PEbene, Init('Neue Gruppe ' + stri(nummer))));
  bNeueEbene.Enabled := cEbenen.Items.Count < MAX_EBENEN;
  bebeneloeschen.Enabled := Pakmaform.Sperre_Eingaben = seKeine;
  cebenen.ItemIndex := cebenen.items.Count - 1;
  cEbenen.State[cEbenen.ItemIndex] := cbChecked;
  Ebenenwahl_Geaendert := True;
  cebenenclick(self);
  cEbenenGruppeChangeInternal;
  Caption := cebenen.Items[cebenen.ItemIndex];
  Pakmaform.SetzeTitel;
	cEbenenDblClick(self);
end;

procedure Tebenenform.bebeneloeschenClick(Sender: TObject);
var
  altindex, Zaehler, Zaehler2, Ebene: Integer;
  Benutzt: boolean;
  Ergebnis: longint;
begin
	if CloseAll then Exit;
	Benutzt := False;
	for Zaehler := 0 to Pakmaform.Ausgaben.Count - 1 do for Zaehler2 := 0 to TGEdit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Count - 1 do
    if PElement(TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Items[Zaehler2]).Ebene = cEbenen.ItemIndex then Benutzt := True;
  if Benutzt then Ergebnis := MessageDlg('Die Gruppe "'+cEbenen.Items[cEbenen.ItemIndex]+'" enthält Elemente. Soll sie und damit auch ihre Elemente wirklich gelöscht werden?', mtConfirmation, [mbYes, mbNo], 0)
  	else Ergebnis := mrYes;
  if Ergebnis = mrYes then
	begin
	  if Pakmaform.Entwicklungsmodus then Glob_Changed := True;
    for Zaehler := 0 to Pakmaform.Ausgaben.Count - 1 do
    begin
    	Zaehler2 := 0;
      while Zaehler2 < TGEdit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Count do
      begin
        Ebene := PElement(TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Items[Zaehler2]).Ebene;
        if Ebene = cEbenen.ItemIndex then TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Free(PElement(TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Items[Zaehler2])) else
        begin
        	if Ebene > cEbenen.ItemIndex then dec(PElement(TGedit(Pakmaform.Ausgaben.Items[Zaehler]).Liste.Items[Zaehler2]).Ebene);
	        inc(Zaehler2);
      	end;
      end;
    end;
    ebenenwahl_geaendert := True;
    cebenengruppechangeInternal;
    altindex := cebenen.ItemIndex;
    cebenen.items.Delete(cebenen.ItemIndex);
    TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).Ebenen.AtDelete(altindex);
    cebenen.ItemIndex := minimum(cebenen.items.Count - 1,altindex);
    bebeneloeschen.Enabled := (cebenen.Items.Count > 1) and (Pakmaform.Sperre_Eingaben = seKeine);
    cebenenclick(self);
    Caption := cebenen.Items[cebenen.ItemIndex];
    Pakmaform.SetzeTitel;
	  Zeichne_Ausgabefenster;
  end;
end;

procedure Tebenenform.bgruppeloeschenClick(Sender: TObject);
var
  alterindex, TextIndex: Integer;
begin
	if MessageDlg('Soll die Ebene "' + cEbenenGruppe.Text + '" wirklich gelöscht werden?', mtConfirmation, [mbYes, mbNo], 0) = mrYes then
  begin
	  if Pakmaform.Entwicklungsmodus then Glob_Changed := True;
    alterindex := cebenengruppe.ItemIndex;
    cebenengruppe.items.Delete(AlterIndex);
    TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Free(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Items[AlterIndex]);
    cEbenenGruppe.ItemIndex := minimum(cebenengruppe.Items.Count - 1,alterindex);
    TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe := cEbenenGruppe.ItemIndex;
    altergruppenname := cebenengruppe.Text;
    ebenenwahl_geaendert := False;
    bgruppeaendern.Enabled := False;
    bgruppeloeschen.Enabled := cEbenenGruppe.Items.Count > 1;
    cEbenenGruppeClick(Self);
    Pakmaform.UpdateMenuItems(Self);
  end;
end;

procedure Tebenenform.bneuegruppeClick(Sender: TObject);
var
  nummer, Zaehler: integer;
  exists: Boolean;
begin
	if Pakmaform.Entwicklungsmodus then Glob_Changed := True;
	ebenenwahl_geaendert := False;
  nummer := 0;
  repeat
    inc(nummer);
    exists := False;
		for zaehler := 0 to cebenengruppe.items.Count - 1 do if cebenengruppe.items.IndexOf('Neue Ebene ' + stri(nummer)) <> -1 then exists := True;
	until not exists;
	cebenengruppe.items.insert(0, 'Neue Ebene ' + stri(nummer));
	cEbenenGruppe.ItemIndex := 0;
	TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe := cEbenenGruppe.ItemIndex;
	AlterGruppenName := cEbenenGruppe.Text;
	TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.AtInsert(0, new(PEbenenGruppe, Init('Neue Ebene ' + stri(nummer))));
	for Zaehler := 0 to cEbenen.Items.Count - 1 do PEbenenGruppe(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Items[cEbenenGruppe.ItemIndex]).Daten.Ebenen[Zaehler] := cEbenen.State[Zaehler] = cbChecked;
	TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).SetzeTitel;
	bgruppeaendern.Enabled := False;
	bGruppeLoeschen.Enabled := True;
	bEbenenGruppeHoch.Enabled := False;
	bEbenenGruppeRunter.Enabled := True;
	Pakmaform.bEbenenGruppeHoch.Enabled := bEbenenGruppeHoch.Enabled;
	Pakmaform.bEbenenGruppeRunter.Enabled := bEbenenGruppeRunter.Enabled;
	cEbenenGruppe.SetFocus;
	Pakmaform.UpdateMenuItems(Self);
end;

procedure Tebenenform.cebenengruppeClick(Sender: TObject);
var
	Zaehler: integer;
begin
	if CloseAll or (Pakmaform.Ausgaben.Count = 0) then exit;
	if Pakmaform.Entwicklungsmodus and (sender <> nil) then Glob_Changed := True;
  ebenenwahl_geaendert := False;
	TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe := cEbenenGruppe.ItemIndex;
  altergruppenname := cebenengruppe.items[cebenengruppe.ItemIndex];
  cEbenenGruppeChangeInternal;
  if not NichtUpdate then
	begin
		for Zaehler := 0 to cEbenen.Items.Count - 1 do if PEbenenGruppe(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Items[cEbenenGruppe.ItemIndex]).Daten.Ebenen[Zaehler] then
    begin
    	cEbenen.State[Zaehler] := cbChecked;
      PEbene(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).Ebenen.Items[Zaehler]).Daten.Sichtbar := True;
    end
    else
    begin
    	cEbenen.State[Zaehler] := cbUnchecked;
      PEbene(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).Ebenen.Items[Zaehler]).Daten.Sichtbar := False;
    end;
		if Sender <> nil then Zeichne_Ausgabefenster;
  end;
  if AnimationselementeUebersichtForm.Showing then AnimationselementeUebersichtForm.Update;
  TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).SetzeTitel;
end;

procedure Tebenenform.bgruppeaendernClick(Sender: TObject);
var
	Zaehler: integer;
begin
	if Pakmaform.Entwicklungsmodus then Glob_Changed := True;
  for Zaehler := 0 to cEbenen.Items.Count - 1 do PEbenenGruppe(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Items[cEbenenGruppe.Items.IndexOf(AlterGruppenName)]).Daten.Ebenen[Zaehler] := cEbenen.State[Zaehler] = cbChecked;
  ebenenwahl_geaendert := False;
  cEbenenGruppeChangeInternal;
end;

procedure Tebenenform.cebenenClickCheck(Sender: TObject);
begin
	if CloseAll then Exit;
	if Pakmaform.Entwicklungsmodus then Glob_Changed := True;
  ebenenwahl_geaendert := True;
  cebenengruppechangeInternal;
  PEbene(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).Ebenen.Items[cEbenen.ItemIndex]).Daten.Sichtbar := cEbenen.State[cEbenen.ItemIndex] = cbChecked;
  TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).AktiveEbene := cEbenen.ItemIndex;
  Pakmaform.SetzeTitel;
  Pakmaform.UpdateMenuItems(Self);
  if AnimationselementeUebersichtForm.Showing then AnimationselementeUebersichtForm.Update;
  NeueElementeform.Update;
  Zeichne_Ausgabefenster;
end;

procedure Tebenenform.bEbeneHochClick(Sender: TObject);
var Index, Zaehler: Integer;
		TempBoolean: Boolean;
    TempEbene: REbene;
begin
	Index := cEbenen.ItemIndex;
  cebenen.items.Exchange(cebenen.ItemIndex - 1,cebenen.ItemIndex);
	with TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]) do
  begin
  	TempEbene := PEbene(Ebenen.Items[Index]).Daten;
    PEbene(Ebenen.Items[Index]).Daten := PEbene(Ebenen.Items[Index - 1]).Daten;
    PEbene(Ebenen.Items[Index - 1]).Daten := TempEbene;
    for Zaehler := 0 to Liste.Count - 1 do
    begin
    	if PElement(Liste.Items[Zaehler]).Ebene = Index then Dec(PElement(Liste.Items[Zaehler]).Ebene)
      else if PElement(Liste.Items[Zaehler]).Ebene = Index - 1 then Inc(PElement(Liste.Items[Zaehler]).Ebene)
    end;
    for Zaehler := 0 to EbenenGruppen.Count - 1 do
    begin
    	TempBoolean := PEbenenGruppe(EbenenGruppen.Items[Zaehler]).Daten.Ebenen[Index];
      PEbenenGruppe(EbenenGruppen.Items[Zaehler]).Daten.Ebenen[Index] := PEbenenGruppe(EbenenGruppen.Items[Zaehler]).Daten.Ebenen[Index - 1];
      PEbenenGruppe(EbenenGruppen.Items[Zaehler]).Daten.Ebenen[Index - 1] := TempBoolean;
    end;
  end;
  cebenenclick(self);
end;

procedure Tebenenform.bEbeneRunterClick(Sender: TObject);
var Index, Zaehler: Integer;
		TempBoolean: Boolean;
    TempEbene: REbene;
begin
	Index := cEbenen.ItemIndex;
	cebenen.items.Exchange(cebenen.ItemIndex, cebenen.ItemIndex + 1);
	with TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]) do
	begin
		TempEbene := PEbene(Ebenen.Items[Index]).Daten;
		PEbene(Ebenen.Items[Index]).Daten := PEbene(Ebenen.Items[Index + 1]).Daten;
		PEbene(Ebenen.Items[Index + 1]).Daten := TempEbene;
		for Zaehler := 0 to Liste.Count - 1 do
		begin
			if PElement(Liste.Items[Zaehler]).Ebene = Index then Inc(PElement(Liste.Items[Zaehler]).Ebene)
			else if PElement(Liste.Items[Zaehler]).Ebene = Index + 1 then Dec(PElement(Liste.Items[Zaehler]).Ebene)
		end;
		for Zaehler := 0 to EbenenGruppen.Count - 1 do
		begin
			TempBoolean := PEbenenGruppe(EbenenGruppen.Items[Zaehler]).Daten.Ebenen[Index];
			PEbenenGruppe(EbenenGruppen.Items[Zaehler]).Daten.Ebenen[Index] := PEbenenGruppe(EbenenGruppen.Items[Zaehler]).Daten.Ebenen[Index + 1];
			PEbenenGruppe(EbenenGruppen.Items[Zaehler]).Daten.Ebenen[Index + 1] := TempBoolean;
		end;
	end;
	cebenenclick(self);
end;

procedure TEbenenform.Update;
var
	Zaehler: Integer;
	MenuItem: TMenuItem;
begin
	if (Pakmaform.AltTopAusgabe = -1) and (Pakmaform.Ausgaben.Count = 0) then	hide;
	if (Pakmaform.Ausgaben.Count = 0) or CloseAll or (Pakmaform.AltTopAusgabe = -1) then exit;
	NichtUpdate := True;
	eEbene.Visible := False;
	cEbenenGruppe.Items.Clear;
  cEbenen.Items.Clear;
	for Zaehler := 3 to Pakmaform.mEbenen.Count - 1 do Pakmaform.mEbenen.Delete(3);
	for Zaehler := 0 to TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Count - 1 do
	begin
		cEbenenGruppe.Items.Add(PEbenenGruppe(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Items[Zaehler]).Daten.Name);
		MenuItem := TMenuItem.Create(self);
		MenuItem.Tag := Zaehler;
		MenuItem.Caption := '&' + Stri(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Count - Zaehler) + ': ' + Trim(PEbenenGruppe(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Items[Zaehler]).Daten.Name);
    MenuItem.Checked := Zaehler = TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe;
    MenuItem.OnClick := Pakmaform.pmEbenenGruppenClick;
		Pakmaform.mEbenen.Insert(Zaehler + 3, MenuItem);
	end;
	for Zaehler := 0 to TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).Ebenen.Count - 1 do
	begin
		cEbenen.Items.Add(PEbene(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).Ebenen.Items[Zaehler]).Daten.Name);
		if PEbene(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).Ebenen.Items[Zaehler]).Daten.Sichtbar then cEbenen.State[Zaehler] := cbChecked else cEbenen.State[Zaehler] := cbUnChecked;
	end;
	cEbenenGruppe.ItemIndex := TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe;
	cEbenen.ItemIndex := TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).AktiveEbene;
	AlterGruppenName := cEbenenGruppe.Items[cEbenenGruppe.ItemIndex];
	cEbenenGruppeChangeInternal;
	bGesamteEbeneMarkieren.Enabled := Aendern_gr;
	bebeneloeschen.Enabled := (cebenen.Items.Count > 1) and (Pakmaform.Sperre_Eingaben = seKeine);
	Caption := cEbenen.Items[cEbenen.ItemIndex];
	NichtUpdate := False;
end;

procedure Tebenenform.cebenenDblClick(Sender: TObject);
begin
	FormResize(Self);
	eEbene.Top := (cEbenen.ItemIndex - cEbenen.TopIndex) * 13 + cEbenen.Top;
  eEbene.Text := cEbenen.Items[cEbenen.ItemIndex];
  eEbene.Visible := True;
  eEbene.SetFocus;
end;

procedure Tebenenform.cebenengruppeKeyDown(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
(*	case Key of
  	VK_RETURN:
    begin
    	if Pakmaform.Entwicklungsmodus then Glob_Changed := True;
      cEbenenGruppe.Items[cEbenenGruppe.Items.IndexOf(AlterGruppenName)] := cEbenenGruppe.Text;
      cEbenenGruppe.ItemIndex := cEbenenGruppe.Items.IndexOf(cEbenenGruppe.Text);
			TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe := cEbenenGruppe.ItemIndex;
      AlterGruppenName := cEbenenGruppe.Text;
      cebenengruppeChangeInternal;
      PEbenenGruppe(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Items[cEbenenGruppe.Items.IndexOf(AlterGruppenName)]).Daten.Name := cEbenenGruppe.Text;
    end;
    VK_ESCAPE:
    begin
    	cEbenenGruppe.Text := cEbenenGruppe.Items[cEbenenGruppe.Items.IndexOf(AlterGruppenName)];
      cebenengruppeChangeInternal;
    end;
 	end;*)
  Pakmaform.FormKeyDown(Self, Key, Shift);
end;

procedure Tebenenform.eEbeneKeyDown(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
	case Key of
  	vk_Return:
    begin
//	    if Pakmaform.Entwicklungsmodus then Glob_Changed := True;
      eEbene.Visible := False;
(*      cEbenen.Items[cEbenen.ItemIndex] := eEbene.Text;
      PEbene(Pakmaform.Ebenen.Items[cEbenen.ItemIndex]).Daten.Name := eEbene.Text;
			Caption := cebenen.Items[cebenen.ItemIndex];
		  Pakmaform.SetzeTitel;*)
      cEbenen.SetFocus;
    end;
(*    vk_Escape:
    begin
    	eEbene.Visible := False;
      cEbenen.SetFocus;
    end;*)
 	end;
  Pakmaform.FormKeyDown(Self, Key, Shift);
end;

procedure Tebenenform.cebenenKeyDown(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
	case Key of
  	VK_RETURN:
			cEbenenDblClick(Self);
  end;
  Pakmaform.FormKeyDown(Self, Key, Shift);
end;

procedure Tebenenform.FormResize(Sender: TObject);
begin
	if cEbenen.ItemHeight * cEbenen.Items.Count + 4 > cEbenen.Height then eEbene.Width := cEbenen.Width - 34 else eEbene.Width := cEbenen.Width - 18;
end;

procedure Tebenenform.eEbeneKeyUp(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
	if CloseAll or (Key = VK_F4) then exit;
  if Pakmaform.Entwicklungsmodus then Glob_Changed := True;
  cEbenen.Items[cEbenen.ItemIndex] := eEbene.Text;
  PEbene(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).Ebenen.Items[cEbenen.ItemIndex]).Daten.Name := eEbene.Text;
  Caption := cebenen.Items[cebenen.ItemIndex];
  Pakmaform.SetzeTitel;
end;

procedure Tebenenform.cebenengruppeDropDown(Sender: TObject);
var Index, Zaehler: Integer;
begin
	Index := cEbenenGruppe.ItemIndex;
  cEbenenGruppe.Items.Clear;
  for Zaehler := 0 to TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Count - 1 do cEbenenGruppe.Items.Add(PEbenenGruppe(TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).EbenenGruppen.Items[Zaehler]).Daten.Name);
  cEbenenGruppe.ItemIndex := Index;
end;

procedure Tebenenform.bEbenenGruppeHochClick(Sender: TObject);
var Index, Zaehler: Integer;
    TempEbenenGruppe: REbenenGruppe;
begin
	Index := TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe;
  cebenenGruppe.Items.Exchange(Index - 1, Index);
  with TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]) do
  begin
  	TempEbenenGruppe := PEbenenGruppe(EbenenGruppen.Items[Index]).Daten;
    PEbenenGruppe(EbenenGruppen.Items[Index]).Daten := PEbenenGruppe(EbenenGruppen.Items[Index - 1]).Daten;
    PEbenenGruppe(EbenenGruppen.Items[Index - 1]).Daten := TempEbenenGruppe;
  end;
  cEbenenGruppe.ItemIndex := Index - 1;
  cebenengruppeclick(self);
end;

procedure Tebenenform.bEbenenGruppeRunterClick(Sender: TObject);
var Index, Zaehler: Integer;
    TempEbenenGruppe: REbenenGruppe;
begin
	Index := TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]).GewaehlteEbenenGruppe;
  cebenenGruppe.Items.Exchange(Index, Index + 1);
  with TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.AltTopAusgabe]) do
  begin
  	TempEbenenGruppe := PEbenenGruppe(EbenenGruppen.Items[Index]).Daten;
    PEbenenGruppe(EbenenGruppen.Items[Index]).Daten := PEbenenGruppe(EbenenGruppen.Items[Index + 1]).Daten;
    PEbenenGruppe(EbenenGruppen.Items[Index + 1]).Daten := TempEbenenGruppe;
  end;
  cEbenenGruppe.ItemIndex := Index + 1;
  cebenengruppeclick(self);
end;

procedure Tebenenform.FormKeyPress(Sender: TObject; var Key: Char);
begin
	if (ord(Key) = 32) and (hkern <> 0) then
	begin
		pakmaform.FormKeyPress(Sender, Key);
		Key := chr(0);
	end;
end;

end.
