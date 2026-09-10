unit fausgopt;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  Buttons, StdCtrls, ExtDlgs, Spin, fpakout, ExtCtrls, ComCtrls;

type
  Td_ausgabefenster = class(TForm)
    ltitel: TLabel;
    eid_fenster_titel: TEdit;
    GroupBox1: TGroupBox;
    rid_fenster_maximiert: TRadioButton;
    rid_fenster_minimiert: TRadioButton;
    rid_fenster_individuell: TRadioButton;
    lbreite: TLabel;
    lhoehe: TLabel;
    babbruch: TBitBtn;
    bok: TBitBtn;
    ladendialog: TOpenPictureDialog;
    eid_fenster_breite: TSpinEdit;
    eid_fenster_hoehe: TSpinEdit;
    GroupBox2: TGroupBox;
    bid_bild_zuweisen: TSpeedButton;
    bid_bild_loeschen: TSpeedButton;
    bid_bild_exportieren: TSpeedButton;
    lXUrsprung: TLabel;
		lYUrsprung: TLabel;
    cid_bild_sichtbar: TCheckBox;
    eid_bild_x: TSpinEdit;
    eid_bild_y: TSpinEdit;
    procedure bid_bild_zuweisenClick(Sender: TObject);
    procedure FormCreate(Sender: TObject);
    procedure bid_bild_loeschenClick(Sender: TObject);
    procedure bid_bild_exportierenClick(Sender: TObject);
    procedure FormShow(Sender: TObject);
    procedure rid_fenster_maximiertClick(Sender: TObject);
		procedure eid_fenster_titelChange(Sender: TObject);
    procedure cid_bild_sichtbarClick(Sender: TObject);
	private
		fenster: tgedit;
		position_gesetzt, alt_nicht_paint, alt_aendern_gr: boolean;
		{ Private-Deklarationen }
	public
    nicht_update: Boolean;
    { Public-Deklarationen }
  end;

var
  d_ausgabefenster: Td_ausgabefenster;

implementation

uses pakconst, pakmain, paksave, pakglob, msutils;

{$R *.DFM}

procedure Td_ausgabefenster.bid_bild_zuweisenClick(Sender: TObject);
var 
  geladen, check_pal: Boolean;
  tempdatei: file;
  bild_datei_datum, temp_long: Longint;
  fullfilename: array[0..255] of Char;
  ext: String;
begin
	nicht_update := True;
	ladendialog.InitialDir := pakmaform.lade_dir;
	ladendialog.FilterIndex := 2;
	ladendialog.filename := '*.bmp';
	if ladendialog.Execute then
	begin
		if pos('.', ladendialog.filename) = 0 then ladendialog.filename := ladendialog.filename + '.bmp';
		screen.cursor := crhourglass;
		strpcopy(fullfilename, ladendialog.filename);
		geladen := True;
		if komprimiere(strpas(fullfilename), td + '\bild' + stri(fenster.ausgabe_nr) + '.tmp') <> -1 then
    {if datei_kopieren(strpas(fullfilename),td+'\bild'+stri(fenster^.ausgabe_nr)+'.tmp',true)=id_ok then}
    begin
      ext := getextfromfile(strpas(fullfilename));
      fenster.hintergrundbild_entfernen;
      with fenster do if gross(ext) = '.BMP' then
        begin
          check_pal := True;
          fenster.bild_bitmap := tbitmap.Create;
					fenster.bild_bitmap.loadfromfile(strpas(fullfilename));
					fenster.bild_bitmap.PixelFormat := pf32bit;
          geladen := True;
          fenster.bild_typ := id_bild_bmp;
				end;
    end
    else geladen := False;
    if not geladen then
    begin
      fenster.bild_bitmap.Free;
      Messagedlg({$ifdef fra}'Error reading the picture'
				{$else}{$ifdef usa}'Error reading the picture'
				{$else}'Fehler beim Laden des Bildes'{$endif}{$endif}, mtError, [mbOK], 0);
		end
		else
		begin
			fenster.bild_status := id_bild_an;
			fenster.bild_datei := strpas(fullfilename);
			bild_datei_datum := fileage(strpas(fullfilename));
			fenster.bild_datum := bild_datei_datum;
		end;
		screen.cursor := crdefault;
	end;
	cid_bild_sichtbar.Checked := fenster.bild_status = id_bild_an;
	cid_bild_sichtbar.Enabled := fenster.bild_status <> id_bild_keines;
	eid_bild_x.Enabled := fenster.bild_status <> id_bild_keines;
	eid_bild_y.Enabled := fenster.bild_status <> id_bild_keines;
	bid_bild_loeschen.Enabled := fenster.bild_status <> id_bild_keines;
	bid_bild_exportieren.Enabled := fenster.bild_status <> id_bild_keines;
	lxursprung.Enabled := fenster.bild_status <> id_bild_keines;
	lyursprung.Enabled := fenster.bild_status <> id_bild_keines;
	eid_bild_x.Text := '0';
	eid_bild_y.Text := '0';
	nicht_update := False;
	fenster.neu_zeichnen;
end;

procedure Td_ausgabefenster.FormCreate(Sender: TObject);
begin
  ladendialog.initialdir := pd;
end;

procedure Td_ausgabefenster.bid_bild_loeschenClick(Sender: TObject);
var 
  datei: file;
begin
	nicht_update := True;
	if fileexists(td + '\bild' + stri(fenster.ausgabe_nr) + '.tmp') then datei_loeschen(td + '\bild' + stri(fenster.ausgabe_nr) + '.tmp');
	fenster.hintergrundbild_entfernen;
  fenster.Bild_Status := id_bild_keines;
  cid_bild_sichtbar.Enabled := fenster.bild_status <> id_bild_keines;
  lxursprung.Enabled := fenster.bild_status <> id_bild_keines;
  lyursprung.Enabled := fenster.bild_status <> id_bild_keines;
  eid_bild_x.Enabled := fenster.bild_status <> id_bild_keines;
  eid_bild_y.Enabled := fenster.bild_status <> id_bild_keines;
  bid_bild_loeschen.Enabled := fenster.bild_status <> id_bild_keines;
  bid_bild_exportieren.Enabled := fenster.bild_status <> id_bild_keines;
  nicht_update := False;
  fenster.neu_zeichnen;
end;

procedure Td_ausgabefenster.bid_bild_exportierenClick(Sender: TObject);
begin
  fenster.hintergrundbild_exportieren;
end;

procedure Td_ausgabefenster.FormShow(Sender: TObject);
begin
	if not position_gesetzt then
	begin
		position_gesetzt := True;
		left := (pakmaform.Width - Width) div 2 + pakmaform.left;
		top := (pakmaform.Height - Height) div 2 + pakmaform.top;
	end;
	fenster := tgedit(pakmaform.ausgaben^.items[pakmaform.topausgabe]);
	alt_aendern_gr := aendern_gr;
	aendern_gr := true;
	alt_nicht_paint := fenster.nicht_paint;
	fenster.nicht_paint := false;
	cid_bild_sichtbar.Enabled := fenster.bild_status <> id_bild_keines;
	lxursprung.Enabled := fenster.bild_status <> id_bild_keines;
	lyursprung.Enabled := fenster.bild_status <> id_bild_keines;
	eid_bild_x.Enabled := fenster.bild_status <> id_bild_keines;
	eid_bild_y.Enabled := fenster.bild_status <> id_bild_keines;
	bid_bild_loeschen.Enabled := fenster.bild_status <> id_bild_keines;
	bid_bild_exportieren.Enabled := fenster.bild_status <> id_bild_keines;
	eid_fenster_titelchange(self);
end;

procedure Td_ausgabefenster.rid_fenster_maximiertClick(Sender: TObject);
var
	alt_aendern_gr: Boolean;
begin
	lbreite.Enabled := rid_fenster_individuell.Checked;
	eid_fenster_breite.Enabled := rid_fenster_individuell.Checked;
	lhoehe.Enabled := rid_fenster_individuell.Checked;
	eid_fenster_hoehe.Enabled := rid_fenster_individuell.Checked;
  if not nicht_update then
  begin
    if rid_fenster_maximiert.Checked then fenster.windowstate := wsmaximized;
    if rid_fenster_individuell.Checked then
    begin
      fenster.windowstate := wsnormal;
			fenster.Width := eid_fenster_breite.Value;
      fenster.Height := eid_fenster_hoehe.Value;
    end;
    if rid_fenster_minimiert.Checked then fenster.windowstate := wsminimized;
    alt_aendern_gr := aendern_gr;
    aendern_gr := True;
    fenster.formresize(self);
    aendern_gr := alt_aendern_gr;
  end;
end;

procedure Td_ausgabefenster.eid_fenster_titelChange(Sender: TObject);
var
	exists: Boolean;
	zaehler: Longint;
begin
	if not nicht_update then
	begin
		fenster.titel := eid_fenster_titel.Text;
		Fenster.SetzeTitel;
	end;
	exists := eid_fenster_titel.Text = '';
	for zaehler := 0 to pakmaform.ausgaben.Count - 1 do if (tgedit(pakmaform.ausgaben.items[zaehler]).titel = eid_fenster_titel.Text) and (tgedit(pakmaform.ausgaben.items[zaehler]) <> fenster) then
			exists := True;
	if exists then ltitel.font.color := clred
	else ltitel.font.color := clwindowtext;
	bok.Enabled := not exists;
end;

procedure Td_ausgabefenster.cid_bild_sichtbarClick(Sender: TObject);
begin
  if not nicht_update then
  begin
    if cid_bild_sichtbar.Enabled then if cid_bild_sichtbar.Checked then fenster.bild_status := id_bild_an 
      else fenster.bild_status := id_bild_aus 
		else fenster.bild_status := id_bild_keines;
		fenster.bild_x := eid_bild_x.Value;
		fenster.bild_y := eid_bild_y.Value;
		fenster.neu_zeichnen;
	end;
end;

end.
