unit foeffnen;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, FileCtrl, paksave, ExtCtrls, pakconst, pakglob, msutils, Grids,
  Outline, DirOutln, Buttons;

type
  Toeffnenform = class(TForm)
    cverzeichnis: TDirectoryListBox;
    claufwerk: TDriveComboBox;
		cdatei: TFileListBox;
    lDateiname: TLabel;
    babbrechen: TButton;
    boeffnen: TButton;
    edatei: TEdit;
    cfilter: TComboBox;
		Label1: TLabel;
		GroupBox1: TGroupBox;
    cruntime: TCheckBox;
		iruntime: TImage;
    cvisedit: TCheckBox;
    ivisedit: TImage;
    ivisedit_zuerst_laden: TImage;
    lpakmaversion: TLabel;
    Label3: TLabel;
		lordner: TLabel;
		Label4: TLabel;
    rvisedit_zuerst_laden: TRadioButton;
    rpakma_zuerst_laden: TRadioButton;
    ipakma_zuerst_laden: TImage;
    ibeim_laden_fragen: TImage;
    cbeim_laden_fragen: TCheckBox;
    PaintBox1: TPaintBox;
    PaintBox2: TPaintBox;
    mBemerkungen: TMemo;
    Label5: TLabel;
    iVorschau: TImage;
    Label6: TLabel;
    bVorschau: TBevel;
    Bevel1: TBevel;
		bSuchen: TSpeedButton;
    GroupBox2: TGroupBox;
    Label7: TLabel;
    cSucheUnterverzeichnisse: TCheckBox;
    bSucheStarten: TButton;
    eSucheBemerkungen: TEdit;
		Label2: TLabel;
    eSucheDateimaske: TEdit;
		cSucheDatei: TListBox;
		lSucheErweiterung: TLabel;
		procedure edateiChange(Sender: TObject);
		procedure FormShow(Sender: TObject);
		procedure cverzeichnisChange(Sender: TObject);
		procedure cfilterChange(Sender: TObject);
		procedure cdateiDblClick(Sender: TObject);
		procedure claufwerkChange(Sender: TObject);
		procedure boeffnenClick(Sender: TObject);
		procedure FormCreate(Sender: TObject);
		procedure cruntimeClick(Sender: TObject);
		procedure cviseditClick(Sender: TObject);
		procedure cdateiClick(Sender: TObject);
		procedure cverzeichnisClick(Sender: TObject);
		procedure rpakma_zuerst_ladenClick(Sender: TObject);
		procedure cbeim_laden_fragenClick(Sender: TObject);
		procedure rpakma_zuerst_ladenDblClick(Sender: TObject);
		procedure bSuchenClick(Sender: TObject);
		procedure bSucheStartenClick(Sender: TObject);
		procedure cSucheDateiClick(Sender: TObject);
		procedure cSucheDateiDblClick(Sender: TObject);
		procedure eSucheBemerkungenChange(Sender: TObject);
		procedure cSucheUnterverzeichnisseClick(Sender: TObject);
		procedure cdateiKeyDown(Sender: TObject; var Key: Word;
			Shift: TShiftState);
	private
		Bemerkungen: TStringList;
		checking: boolean;
		procedure SearchFileInSubDirs(var FileName: String; FileNamePos: Integer);
		procedure NewDirectory;
		function ReadProjectInfo(FileName: String; ReadAll: Boolean): Boolean;
		{ Private-Deklarationen }
	public
		temp_projekt_header: rprojekt_header;
		temp_projekt_daten: rprojekt_daten;
		{ Public-Deklarationen }
	end;

var
	oeffnenform: Toeffnenform;

implementation

uses pakmain, fdebug;

{$R *.DFM}

procedure Toeffnenform.SearchFileInSubDirs(var FileName: String; FileNamePos: Integer);
var Dirs, Files: TSearchRec;
		Dir, Name, OldName, TempFileName, Line: String;
		Info, SearchTexts: TStringList;
		Counter, Counter2: Integer;
		Found: Boolean;
begin
	Info := TStringList.Create;
	SearchTexts := TStringList.Create;
	Dir := GetDirFromFile(FileName);
	Name := GetNameFromFile(FileName);
	FindFirst(FileName, faAnyFile, Files);
	OldName := '';
	while (ioresult = 0) and (OldName <> Files.Name) do
	begin
		OldName := Files.Name;
		Found := False;
		if eSucheBemerkungen.Text = '' then Found := True
		else
		begin
			if ReadProjectInfo(Dir + '\' + Files.Name, False) then
			begin
				TempFileName := td + '\' + GetNameWithoutExtFromFile(Files.Name) + '.txt';
				if FileExists(TempFileName) then
				begin
					Info.LoadFromFile(TempFileName);
					SearchTexts.Clear;
					SearchTexts.AddStrings(Bemerkungen);
					Counter := 0;
					while (Counter < Info.Count) and not Found do
					begin
						Line := Gross(Info.Strings[Counter]);
						Counter2 := 0;
						while Counter2 < SearchTexts.Count do
							if Pos(SearchTexts.Strings[Counter2], Line) <> 0 then SearchTexts.Delete(Counter2) else Inc(Counter2);
						Found := SearchTexts.Count = 0;
						Inc(Counter);
					end;
					Datei_loeschen(TempFileName);
				end;
			end;
		end;
		if Found and (Files.Name <> '.') and (Files.Name <> '..') then cSucheDatei.Items.Add(Copy(Dir + '\' + Files.Name, FileNamePos, Length(Dir + '\' + Files.Name)));
		FindNext(Files);
	end;
	FindClose(Files);
	Info.Free;
	SearchTexts.Free;
	if not cSucheUnterverzeichnisse.Checked then Exit;
	FindFirst(Dir + '\*', faDirectory, Dirs);
	OldName := '';
	while (ioresult = 0) and (OldName <> Dirs.Name) do
	begin
		OldName := Dirs.Name;
		if (Dirs.Name <> '.') and (Dirs.Name <> '..') then
		begin
			TempFileName := Dir + '\' + Dirs.Name + '\' + Name;
			SearchFileInSubDirs(TempFilename, FileNamePos);
		end;
		FindNext(Dirs);
	end;
	findclose(Dirs);
end;

procedure Toeffnenform.NewDirectory;
begin
	cdatei.directory := cverzeichnis.directory;
	edatei.Text := cdatei.mask;
	if cverzeichnis.directory[length(cverzeichnis.directory)] <> '\' then lordner.Caption := cverzeichnis.directory + '\'
	else lordner.Caption := cverzeichnis.directory;
end;

function Toeffnenform.ReadProjectInfo(FileName: String; ReadAll: Boolean): Boolean;
var
	datei: file;
	laden: Boolean;
	dateiattr: Longint;
	buf, laufwerk: array[0..255] of Char;
	tempdatei, Dateiname: String;
	version49: real48;
begin
	ReadProjectInfo := False;
	version49 := 4.9;
	temp_projekt_header.version := 0;
	strpcopy(laufwerk, FileName[1] + ':\');
	if (betriebssystem.dwPlatformId = ver_platform_win32_nt) or netz or (getdrivetype(laufwerk) <> drive_fixed) then
	begin
		tempdatei := td + '\' + getnamewithoutextfromfile(FileName) + '.tmp';
		datei_kopieren(FileName, tempdatei);
		strpcopy(buf, tempdatei);
		setfileattributes(buf, faarchive);
	end
	else tempdatei := FileName;
	if fileexists(tempdatei) then
	begin
		strpcopy(buf, FileName);
		{$i-}
		dateiattr := getfileattributes(buf);
		setfileattributes(buf, faarchive);
		{$i+}
		{$i-}
		assignfile(datei, tempdatei);
		reset(datei);
		{$i+}
		laden := ioresult = 0;
		if not laden then
		begin
			if ReadAll then lpakmaversion.Caption := 'PAKMA-Version: Bitte eine Datei auswählen!';
		end
		else
		begin
			closefile(datei);
			reset(datei, projekt_header_size);
			if FileSize(Datei) > Projekt_Header_Size then	blockread(datei, temp_projekt_header, 1)
			else temp_projekt_header.pakmaname := '';
			closefile(datei);
			if copy(temp_projekt_header.pakmaname, 1,5) <> 'Pakma' then
			begin
				laden := False;
				if ReadAll then lpakmaversion.Caption := 'PAKMA-Version: Keine gültige Projekt-Datei!'
			end;
		end;
		if laden then
		begin
			ReadProjectInfo := True;
			if ReadAll then bOeffnen.Enabled := True;
			Dateiname := GetNameWithoutExtFromFile(FileName);
			Datei_loeschen(td + '\' + Dateiname + '.txt');
			Datei_loeschen(td + '\' + Dateiname + '.bmp');
			reset(datei, projekt_header_size);
			recsize := projekt_header_size;
			blockread(datei, temp_projekt_header, 1);
			closefile(datei);
			laden := temp_projekt_header.dateigroesse = dateigroesse(tempdatei);
			reset(datei, projekt_header_size);
			recsize := projekt_header_size;
			blockread(datei, temp_projekt_header, 1);
			if not laden then if ReadAll then lpakmaversion.Caption := 'PAKMA-Version: Die Projekt-Datei ist beschädigt!';
			if laden then
			begin
				laden := temp_projekt_header.pakmaname = 'Pakma-Projekt';
				if not laden then if ReadAll then lpakmaversion.Caption := 'PAKMA-Version: Keine gültige Projekt-Datei!';
			end;
			if laden then
			begin
				lade_puffer := new(ppuffer);
				temp_projekt_daten := pprojekt_daten(lade_block(datei))^;
				if (temp_projekt_header.version > version49) or ((temp_projekt_header.version = version49) and (temp_projekt_daten.build >= 11)) then
				begin
					recsize := 1;
					reset(datei, 1);
					temp_projekt_Daten.bemerkungen_seek := temp_projekt_Daten.bemerkungen_seek;
					seek(datei, temp_projekt_Daten.bemerkungen_seek);
					datei_abtrennen(datei, td + '\' + Dateiname + '.txt');
					if ReadAll then
					begin
						datei_abtrennen(datei, td + '\' + Dateiname + '.bm_');
						if FileExists(td + '\' + Dateiname + '.bm_') then entkomprimiere(td + '\' + Dateiname + '.bm_', td + '\' + Dateiname + '.bmp');
						datei_loeschen(td + '\' + Dateiname + '.bm_');
						if FileExists(td + '\' + Dateiname + '.txt') then mBemerkungen.Lines.LoadFromFile(td + '\' + Dateiname + '.txt')
						else mBemerkungen.Clear;
						Datei_loeschen(td + '\' + Dateiname + '.txt');
					end;
				end
				else if ReadAll then
				begin
					mBemerkungen.Lines.Clear;
					mBemerkungen.Lines.Add('Keine Bemerkungen verfügbar!');
				end;
				dispose(lade_puffer);
			end;
			closefile(datei);
		end;
	end;
	if (betriebssystem.dwPlatformId = ver_platform_win32_nt) or netz or (getdrivetype(laufwerk) <> drive_fixed) then Datei_loeschen(td + '\' + getnamewithoutextfromfile(FileName) + '.tmp');
end;

procedure Toeffnenform.edateiChange(Sender: TObject);
var
	datei: file;
	laden: Boolean;
	dateiattr: Longint;
	buf, laufwerk: array[0..255] of Char;
	tempdatei, Dateiname: String;
	version49: real48;
begin
	checking := true;
	version49 := 4.9;
	temp_projekt_header.version := 0;
	cruntime.Checked := False;
	cvisedit.Checked := False;
	rpakma_zuerst_laden.Checked := False;
	rvisedit_zuerst_laden.Checked := False;
	cbeim_laden_fragen.Checked := False;
	cruntime.Enabled := False;
	cvisedit.Enabled := False;
	rpakma_zuerst_laden.Enabled := False;
	rvisedit_zuerst_laden.Enabled := False;
	cbeim_laden_fragen.Enabled := False;
	laden := False;
	boeffnen.Enabled := False;
	if (edatei.Text <> '') and showing and (pos('*', edatei.Text) = 0) and fileexists(lordner.Caption + edatei.Text) then
	begin
		Dateiname := GetNameWithoutExtFromFile(eDatei.Text);
		if ReadProjectInfo(lOrdner.Caption + eDatei.Text, True) then
		begin
			laden := True;
			if FileExists(td + '\' + Dateiname + '.bmp') then
			begin
				iVorschau.Picture.Bitmap.LoadFromFile(td + '\' + Dateiname + '.bmp');
				iVorschau.Picture.Bitmap.PixelFormat := pf32bit;
			end
			else
			begin
				with iVorschau.Picture.Bitmap do
				begin
					Width := 200;
					Height := 148;
					Canvas.Brush.Color := clWhite;
					Canvas.Pen.Color := clWhite;
					Canvas.Font.Color := clBlack;
					Canvas.Rectangle(0, 0, 200, 148);
					Canvas.TextOut((200 - Canvas.TextWidth('Keine Vorschau verfügbar!')) div 2, (148 - Canvas.TextHeight('Keine Vorschau verfügbar!')) div 2, 'Keine Vorschau verfügbar!');
				end;
			end;
			datei_loeschen(td + '\' + Dateiname + '.bmp');
			lpakmaversion.Caption := 'PAKMA-Version: ' + strr(temp_projekt_header.version, 2);
			if temp_projekt_header.version >= 4.4 then
			begin
				//            lpakmaversion.caption:=lpakmaversion.caption+' Build '+stri(temp_projekt_daten.build);
				cruntime.Checked := temp_projekt_daten.kern_compiliert <> id_nicht_compiliert;
				cvisedit.Checked := temp_projekt_daten.visedit;
				rpakma_zuerst_laden.Checked := cvisedit.Checked and (temp_projekt_daten.was_zuerst_laden = cspakma);
				rvisedit_zuerst_laden.Checked := cvisedit.Checked and (temp_projekt_daten.was_zuerst_laden = csvisedit);
				cbeim_laden_fragen.Checked := cvisedit.Checked and (temp_projekt_daten.was_zuerst_laden = csfragen);
				cruntime.Enabled := True;
				cvisedit.Enabled := True;
				cviseditclick(self);
			end;
			{$i-}
			setfileattributes(buf, dateiattr);
			{$i+}
		end;
	end
	else lpakmaversion.Caption := 'PAKMA-Version: Bitte eine Datei auswählen!';
	if not laden then
	begin
		mBemerkungen.Lines.Clear;
		with iVorschau.Picture.Bitmap do
		begin
			Width := 200;
			Height := 148;
			Canvas.Brush.Color := clWhite;
			Canvas.Pen.Color := clWhite;
			Canvas.Rectangle(0, 0, 200, 148);
		end;
	end;
	bVorschau.Height := iVorschau.Height + 4;
	if boeffnen.Enabled then rpakma_zuerst_ladenclick(self);
	checking := false;
end;

procedure Toeffnenform.FormShow(Sender: TObject);
var
	tempdir: String;
begin
	left := (pakmaform.Width - Width) div 2 + pakmaform.left;
	top := (pakmaform.Height - Height) div 2 + pakmaform.top;
	cverzeichnis.update;
	cdatei.update;
	babbrechen.SetFocus;
	claufwerk.drive := getdrivefromfile(pakmaform.lade_dir);
	cverzeichnis.directory := pakmaform.lade_dir;
	cdatei.filename := '';
	cfilter.ItemIndex := 0;
	boeffnen.Enabled := False;
	cdatei.ItemIndex := -1;
	cdatei.mask := '*.prj;*.prv';
	cfilterchange(self);
	edatei.Text := cdatei.mask;
	cruntime.Checked := False;
	cvisedit.Checked := False;
	rpakma_zuerst_laden.Checked := False;
	rvisedit_zuerst_laden.Checked := False;
	cbeim_laden_fragen.Checked := False;
	cruntimeclick(self);
	cviseditclick(self);
	rpakma_zuerst_ladenclick(self);
	mBemerkungen.Clear;
	with iVorschau.Picture.Bitmap do
	begin
		Width := 200;
		Height := 148;
		Canvas.Brush.Color := clWhite;
		Canvas.Pen.Color := clWhite;
		Canvas.Rectangle(0, 0, 200, 148);
	end;
end;

procedure Toeffnenform.cverzeichnisChange(Sender: TObject);
begin
	NewDirectory;
	if bSuchen.Down then bSucheStartenClick(Self);
end;

procedure Toeffnenform.cfilterChange(Sender: TObject);
begin
	case cfilter.ItemIndex of
		0:
		begin
			cdatei.mask := '*.prj;*.prv';
			lSucheErweiterung.Caption := '.prj/prv';
		end;
		1:
		begin
			cdatei.mask := '*.prj';
			lSucheErweiterung.Caption := '.prj';
		end;
		2:
		begin
			cdatei.mask := '*.prv';
			lSucheErweiterung.Caption := '.prv';
		end;
		3:
		begin
			cdatei.mask := '*.*';
			lSucheErweiterung.Caption := '.*';
		end;
  end;
  cverzeichnischange(self);
end;

procedure Toeffnenform.cdateiDblClick(Sender: TObject);
begin
  if boeffnen.Enabled then boeffnenclick(self);
end;

procedure Toeffnenform.claufwerkChange(Sender: TObject);
var 
	altlaufwerk: Char;
begin
	if showing then
  begin
    altlaufwerk := cverzeichnis.directory[1];
    {$i-}
    if not directoryexists(claufwerk.drive + ':\') then claufwerk.drive := altlaufwerk;
    cverzeichnis.directory := claufwerk.drive + ':\';
    {$i+}
    edatei.Text := cdatei.mask;
  end;
end;

procedure Toeffnenform.boeffnenClick(Sender: TObject);
begin
  modalresult := mrOk;
end;

procedure Toeffnenform.FormCreate(Sender: TObject);
begin
	Height := Height - ClientHeight - 27 + 425;
	if (runtime_bmp <> nil) and not runtime_bmp.Empty then
		iruntime.Canvas.copyrect(rect(0,0,16,16), runtime_bmp.canvas, classes.rect(0,0,16,16));
	if (visedit_bmp <> nil) and not visedit_bmp.Empty then
		ivisedit.Canvas.copyrect(rect(0,0,16,16), visedit_bmp.canvas, classes.rect(0,0,16,16));
	if (was_zuerst_laden_bmp <> nil) and not was_zuerst_laden_bmp.Empty then
	begin
		ipakma_zuerst_laden.Canvas.copyrect(rect(0,0,46,16), was_zuerst_laden_bmp.canvas, classes.rect(0,0,46,16));
		ivisedit_zuerst_laden.Canvas.copyrect(rect(0,0,46,16), was_zuerst_laden_bmp.canvas, classes.rect(46,0,92,16));
		ibeim_laden_fragen.Canvas.copyrect(rect(0,0,46,16), was_zuerst_laden_bmp.canvas, classes.rect(92,0,138,16));
	end;
end;

procedure Toeffnenform.cruntimeClick(Sender: TObject);
begin
  cruntime.Checked := (temp_projekt_header.version > 4.4) and (temp_projekt_daten.kern_compiliert <> id_nicht_compiliert);
	if (runtime_bmp <> nil) and not runtime_bmp.Empty then
  if cruntime.Checked then iruntime.Canvas.copyrect(rect(0,0,16,16), runtime_bmp.canvas, classes.rect(0,0,16,16))
  else iruntime.Canvas.copyrect(rect(0,0,16,16), runtime_bmp.canvas, classes.rect(16,0,32,16));
end;

procedure Toeffnenform.cviseditClick(Sender: TObject);
begin
	cvisedit.Checked := (temp_projekt_header.version > 4.4) and temp_projekt_daten.visedit;
	rpakma_zuerst_laden.Enabled := cvisedit.Checked;
	rvisedit_zuerst_laden.Enabled := cvisedit.Checked and visedit_vorhanden;
  cbeim_laden_fragen.Enabled := cvisedit.Checked;
  ipakma_zuerst_laden.Visible := rpakma_zuerst_laden.Enabled;
  ivisedit_zuerst_laden.Visible := rvisedit_zuerst_laden.Enabled;
  ibeim_laden_fragen.Visible := cbeim_laden_fragen.Enabled;
  if cvisedit.Checked then ivisedit.Canvas.copyrect(rect(0,0,16,16), visedit_bmp.canvas, classes.rect(0,0,16,16))
	else ivisedit.Canvas.copyrect(rect(0,0,16,16), visedit_bmp.canvas, classes.rect(16,0,32,16));
end;

procedure Toeffnenform.cdateiClick(Sender: TObject);
begin
  edatei.Text := getnamefromfile(cdatei.filename);
end;

procedure Toeffnenform.cverzeichnisClick(Sender: TObject);
begin
	cverzeichnischange(self);
end;

procedure Toeffnenform.rpakma_zuerst_ladenClick(Sender: TObject);
begin
  if not cbeim_laden_fragen.Checked then rpakma_zuerst_laden.Checked := cvisedit.Checked and (temp_projekt_header.version > 4.4) and (temp_projekt_daten.was_zuerst_laden = cspakma);
  if not cbeim_laden_fragen.Checked then rvisedit_zuerst_laden.Checked := cvisedit.Checked and (temp_projekt_header.version > 4.4) and (temp_projekt_daten.was_zuerst_laden = csvisedit);
  boeffnen.Enabled := (pos('*', edatei.Text) = 0) and not cbeim_laden_fragen.Checked or (cbeim_laden_fragen.Checked and (rpakma_zuerst_laden.Checked or rvisedit_zuerst_laden.Checked));
  cbeim_laden_fragenclick(self);
end;

procedure Toeffnenform.cbeim_laden_fragenClick(Sender: TObject);
begin
  cbeim_laden_fragen.Checked := cvisedit.Checked and (temp_projekt_daten.was_zuerst_laden = csfragen);
  if cbeim_laden_fragen.Checked and not visedit_vorhanden then rpakma_zuerst_laden.Checked := True;
  if cbeim_laden_fragen.Checked and cbeim_laden_fragen.Enabled and not (rpakma_zuerst_laden.Checked or rvisedit_zuerst_laden.Checked) then
  begin
    rpakma_zuerst_laden.font.color := clred;
    rvisedit_zuerst_laden.font.color := clred;
  end
  else
  begin
    rpakma_zuerst_laden.font.color := clblack;
    rvisedit_zuerst_laden.font.color := clblack;
  end;
end;

procedure Toeffnenform.rpakma_zuerst_ladenDblClick(Sender: TObject);
begin
	if bOeffnen.Enabled then boeffnenClick(Self);
end;

procedure Toeffnenform.bSuchenClick(Sender: TObject);
begin
	if bSuchen.Down then
	begin
		bSucheStartenClick(Self);
		Height := Height - ClientHeight - 27 + 558;
		lDateiname.Caption := 'Datei&name mit Sucheigenschaft:';
		cSucheDatei.Visible := True;
		cDatei.Visible := False;
		bSucheStarten.Default := True;
		bOeffnen.Default := False;
		eSucheBemerkungen.SetFocus;
	end
	else
	begin
		Height := Height - ClientHeight - 27 + 425;
		lDateiname.Caption := 'Datei&name:';
		cDatei.Visible := True;
		cSucheDatei.Visible := False;
		cDateiClick(Self);
		bOeffnen.Default := True;
		bSucheStarten.Default := False;
	end;
end;

procedure Toeffnenform.bSucheStartenClick(Sender: TObject);
var FileName: String;
		BlankPos: Integer;
begin
	Screen.Cursor := crHourglass;
	eSucheBemerkungenChange(Self);
	checking := true;
	Bemerkungen := TStringList.Create;
	Bemerkungen.Clear;
	if eSucheBemerkungen.Text <> '' then
	begin
		FileName := eSucheBemerkungen.Text;
		BlankPos := Pos(' ', FileName);
		while BlankPos <> 0 do
		begin
			if BlankPos > 1 then Bemerkungen.Add(Gross(Copy(FileName, 1, BlankPos - 1)));
			FileName := Copy(FileName, BlankPos + 1, Length(FileName));
			BlankPos := Pos(' ', FileName);
		end;
    if Trim(FileName) <> '' then Bemerkungen.Add(Gross(FileName));
	end;
	if lSucheErweiterung.Caption = '.prj/prv' then
	begin
		FileName := lOrdner.Caption + eSucheDateimaske.Text + '.prj';
		SearchFileInSubDirs(FileName, Length(lOrdner.Caption) + 1);
		FileName := lOrdner.Caption + eSucheDateimaske.Text + '.prv';
		SearchFileInSubDirs(FileName, Length(lOrdner.Caption) + 1);
	end
	else
	begin
		FileName := lOrdner.Caption + eSucheDateimaske.Text + lSucheErweiterung.Caption;
		SearchFileInSubDirs(FileName, Length(lOrdner.Caption) + 1);
	end;
	Bemerkungen.Free;
	checking := false;
	Screen.Cursor := crDefault;
end;

procedure Toeffnenform.cSucheDateiClick(Sender: TObject);
begin
	edatei.Text := cSucheDatei.Items[cSucheDatei.ItemIndex];
end;

procedure Toeffnenform.cSucheDateiDblClick(Sender: TObject);
begin
	if boeffnen.Enabled then boeffnenclick(self);
end;

procedure Toeffnenform.eSucheBemerkungenChange(Sender: TObject);
begin
	cSucheDatei.Items.Clear;
	NewDirectory;
end;

procedure Toeffnenform.cSucheUnterverzeichnisseClick(
	Sender: TObject);
begin
	eSucheBemerkungenChange(Self);
	bSucheStartenClick(Self);
end;


procedure Toeffnenform.cdateiKeyDown(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
	if Checking then Key := 0;
end;

end.
