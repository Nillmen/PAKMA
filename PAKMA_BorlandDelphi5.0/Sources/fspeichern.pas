unit fspeichern;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, FileCtrl, paksave, ExtCtrls, pakconst, pakglob, Buttons;

type
  Tspeichernform = class(TForm)
    cruntime: TCheckBox;
    speicherndialog: TSaveDialog;
    GroupBox1: TGroupBox;
    raktuellesvisedit: TRadioButton;
    rfremdesvisedit: TRadioButton;
    rkeinvisedit: TRadioButton;
    efremdesvisedit: TEdit;
    Bevel2: TBevel;
    iruntime: TImage;
    ivisedit: TImage;
    Label2: TLabel;
    Label1: TLabel;
    cverzeichnis: TDirectoryListBox;
    claufwerk: TDriveComboBox;
		cdatei: TFileListBox;
    edatei: TEdit;
    cfilter: TComboBox;
    Label3: TLabel;
    lordner: TLabel;
    Label4: TLabel;
    babbrechen: TButton;
    bspeichern: TButton;
    Panel1: TPanel;
    rpakma_zuerst_laden: TRadioButton;
    rvisedit_zuerst_laden: TRadioButton;
    rbeim_laden_fragen: TRadioButton;
    ipakma_zuerst_laden: TImage;
    ivisedit_zuerst_laden: TImage;
    ibeim_laden_fragen: TImage;
    bdurchsuchen: TSpeedButton;
    Label5: TLabel;
    mBemerkungen: TMemo;
    Label6: TLabel;
    iVorschau: TImage;
    Bevel1: TBevel;
    bVorschau: TBevel;
    procedure edateiChange(Sender: TObject);
    procedure FormShow(Sender: TObject);
		procedure cverzeichnisChange(Sender: TObject);
		procedure cfilterChange(Sender: TObject);
		procedure cdateiDblClick(Sender: TObject);
		procedure claufwerkChange(Sender: TObject);
		procedure bdurchsuchenClick(Sender: TObject);
		procedure efremdesviseditChange(Sender: TObject);
		procedure bspeichernClick(Sender: TObject);
		procedure rkeinviseditClick(Sender: TObject);
		procedure FormCreate(Sender: TObject);
		procedure cruntimeClick(Sender: TObject);
		procedure FormActivate(Sender: TObject);
		procedure cdateiClick(Sender: TObject);
		procedure cverzeichnisClick(Sender: TObject);
	private
		{ Private-Deklarationen }
	public
		{ Public-Deklarationen }
	end;

var
	speichernform: Tspeichernform;

implementation

uses pakmain, msutils, fpakout, pakkern;

{$R *.DFM}

procedure Tspeichernform.edateiChange(Sender: TObject);
begin
  if (edatei.Text <> '') and showing then if (not rfremdesvisedit.Checked or fileexists(efremdesvisedit.Text)) and (pos('*', edatei.Text) = 0) then
    begin
      bspeichern.Enabled := True;
    end
    else
    begin
      bspeichern.Enabled := False;
    end;
end;

procedure Tspeichernform.FormShow(Sender: TObject);
var 
	tempdir: String;
	Ausgabefenster: TGEdit;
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
	bspeichern.Enabled := False;
	cdatei.ItemIndex := -1;
	cdatei.mask := '*.prj';
	cfilterchange(self);
	if strpas(pakmaform.projektfullfilename) = '' then
	begin
		edatei.Text := cdatei.mask
	end
	else
	begin
		edatei.Text := getnamefromfile(strpas(pakmaform.projektfullfilename));
	end;
	cruntime.Enabled := (compiliert <> id_nicht_compiliert) or compiler_vorhanden;
	cruntime.Checked := pakmaform.projektoptionen.kern_compiliert <> id_nicht_compiliert;
	rpakma_zuerst_laden.Checked := pakmaform.projektoptionen.was_zuerst_laden = cspakma;
	rvisedit_zuerst_laden.Checked := pakmaform.projektoptionen.was_zuerst_laden = csvisedit;
	rbeim_laden_fragen.Checked := pakmaform.projektoptionen.was_zuerst_laden = csfragen;
	raktuellesvisedit.Enabled := FileExists(td + '\' + getnamewithoutextfromfile(strpas(Pakmaform.projektfullfilename)) + '.ved');
	raktuellesvisedit.Checked := pakmaform.projektoptionen.visedit;
	rkeinvisedit.Checked := not pakmaform.projektoptionen.visedit;
	efremdesvisedit.Text := '';
	cruntimeclick(self);
	rkeinviseditclick(self);
	if FileExists(td+'\Bemerkungen.txt') then	mBemerkungen.Lines.LoadFromFile(td+'\Bemerkungen.txt')
	else mBemerkungen.Clear;
	with iVorschau.Picture.Bitmap do
	begin
		Width := 200;
		if pakmaform.alttopausgabe = -1 then
		begin
			Height := 148;
			Canvas.Brush.Color := clWhite;
			Canvas.Pen.Color := clWhite;
			Canvas.Font.Color := clBlack;
			Canvas.Rectangle(0, 0, 200, 148);
			Canvas.TextOut((200 - Canvas.TextWidth('Kein Ausgabefenster!')) div 2, (148 - Canvas.TextHeight('Kein Ausgabefenster!')) div 2, 'Kein Ausgabefenster!');
		end
		else
		begin
			Ausgabefenster := TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.alttopausgabe]);
			Height := Round(200 * Ausgabefenster.ClientHeight / Ausgabefenster.ClientWidth);
			Ausgabefenster.Loesche_markierungen;
			if Ausgabefenster.zwischenspeichern = False then
			begin
				Ausgabefenster.zwischenspeichern := True;
				Ausgabefenster.oldwidth := 0;
				Ausgabefenster.oldheight := 0;
				Ausgabefenster.formresize(self);
				Canvas.CopyRect(Rect(0, 0, Width, Height), Ausgabefenster.Animations_Canvas, Rect(0, 0, Ausgabefenster.ClientWidth, Ausgabefenster.ClientHeight));
				Ausgabefenster.zwischenspeichern := False;
				Ausgabefenster.oldwidth := 0;
				Ausgabefenster.oldheight := 0;
				Ausgabefenster.formresize(self);
			end
			else Canvas.CopyRect(Rect(0, 0, Width, Height), Ausgabefenster.Animations_Canvas, Rect(0, 0, Ausgabefenster.ClientWidth, Ausgabefenster.ClientHeight));
		end;
	end;
	bVorschau.Height := iVorschau.Height + 4;
end;

procedure Tspeichernform.cverzeichnisChange(Sender: TObject);
begin
	cdatei.directory := cverzeichnis.directory;
	if cverzeichnis.directory[length(cverzeichnis.directory)] <> '\' then lordner.Caption := cverzeichnis.directory + '\'
  else lordner.Caption := cverzeichnis.directory;
end;

procedure Tspeichernform.cfilterChange(Sender: TObject);
begin
  case cfilter.ItemIndex of
    0: cdatei.mask := '*.prj';
    1: cdatei.mask := '*.prv';
    2: cdatei.mask := '*.*';
  end;
  cverzeichnischange(self);
end;

procedure Tspeichernform.cdateiDblClick(Sender: TObject);
begin
	if bspeichern.Enabled then bspeichernclick(self);
end;

procedure Tspeichernform.claufwerkChange(Sender: TObject);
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
  end;
  cverzeichnischange(self);
end;

procedure Tspeichernform.bdurchsuchenClick(Sender: TObject);
var 
  projekt: String;
begin
  projekt := strpas(pakmaform.projektfullfilename);
  if projekt = '' then speicherndialog.filename := '*.ved'
  else
  begin
    if pos('.', projekt) = 0 then projekt := projekt + '.ved'
    else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '.ved';
		speicherndialog.filename := projekt;
  end;
  speicherndialog.initialdir := pakmaform.lade_dir;
	if speicherndialog.Execute then efremdesvisedit.Text := speicherndialog.FileName;
end;

procedure Tspeichernform.efremdesviseditChange(Sender: TObject);
begin
  edateichange(self);
  rfremdesvisedit.Checked := True;
end;

procedure Tspeichernform.bspeichernClick(Sender: TObject);
var 
  ergebnis: Longint;
  msg: tmessage;
  buf: array[0..255] of Char;
  datei: file;
begin
	if rkeinvisedit.checked then edatei.Text := GetNameWithoutExtFromFile(edatei.Text) + '.prj'
	else edatei.Text := GetNameWithoutExtFromFile(edatei.Text) + '.prv';
	if fileexists(lordner.Caption + edatei.Text) then ergebnis := messagedlg('Die Datei "' + lordner.Caption + edatei.Text + '" existiert bereits. Überschreiben?', mtConfirmation, [mbYes, mbNo], 0)
	else ergebnis := mrYes;
	if ergebnis = mrYes then
	begin
		modalresult := mrOk;
		mBemerkungen.Lines.SaveToFile(td+'\Bemerkungen.txt');
		if cruntime.Checked then
		begin
			if compiliert = id_nicht_compiliert then
			begin
(*				if pakmaform.merneutstarten.enabled then pakmaform.merneutstartenclick(self) else pakmaform.mstart_reproduktionclick(self);
				repeat
					application.processmessages;
				until not pakmaform.Timer.enabled;
				if compiliert<>id_nicht_compiliert then
				begin
					repeat
						application.processmessages;
					until hkern<>0;
					sendmessage(hkern,wm_fastterminatekern,0,0);
					pakmaform.endmeldung(msg);
					set_kern_inaktiv;
				end;*)
				if kern_starten(True) then
				begin
					assignfile(datei, td + '\t.err');
					repeat
						application.ProcessMessages;
						{$i-}
						reset(datei);
						{$i+}
					until ioresult = 0;
					closefile(datei);
					if pakmaform.read_errorfile then compiliert := id_start_repro
					else compiliert := id_nicht_compiliert;
				end
				else compiliert := id_nicht_compiliert;
			end;
			if compiliert <> id_nicht_compiliert then
			begin
				if not checkstartwerte then ergebnis :=
						messagedlg('Die Startwerte enthalten neben reinen Zahlen auch Formeln und/oder Variablenbezüge. Zum Bearbeiten der Startwerte im Sofortstart-Modus sind allerdings nur Zahlen erlaubt. Startwerte jetzt ändern?',
						mtConfirmation, [mbYes, mbNo, mbCancel], 0)
				else ergebnis := mrNo;
				if ergebnis = mrYes then
				begin
					modalresult := mrCancel;
					pakmaform.mstartwerteclick(self);
				end
				else if ergebnis = mrCancel then modalresult := mrNone;
			end
			else
			begin
				messagedlg('Das Kernprogramm konnte nicht compiliert werden! Das Projekt wurde deswegen nicht gespeichert.', mtError, [mbOK], 0);
				modalresult := mrCancel;
			end;
		end;
		if modalresult = mrOk then
		begin
			{$i-}
			strpcopy(buf, lordner.Caption + edatei.Text);
			setfileattributes(buf, faarchive);
			{$i+}
			datei_loeschen(lordner.Caption + edatei.Text);
      if cruntime.Enabled and cruntime.Checked then pakmaform.projektoptionen.kern_compiliert := compiliert 
      else pakmaform.projektoptionen.kern_compiliert := id_nicht_compiliert;
			pakmaform.projektoptionen.visedit := not rkeinvisedit.Checked;
      if raktuellesvisedit.Checked then datei_kopieren(td + '\' + getnamewithoutextfromfile(strpas(pakmaform.ProjektFullFileName)) + '.ved', td + '\' + getnamewithoutextfromfile(edatei.Text) + '.ved');
      if rfremdesvisedit.Checked then if uppercase(td + '\' + getnamewithoutextfromfile(edatei.Text) + '.ved') <> uppercase(efremdesvisedit.Text) then datei_kopieren(efremdesvisedit.Text, td + '\' +
            getnamewithoutextfromfile(edatei.Text) + '.ved');
      if rkeinvisedit.Checked(*or (uppercase(getnamewithoutextfromfile(strpas(pakmaform.projektfullfilename)))<>uppercase(getnamewithoutextfromfile(edatei.text)))*) then
        datei_loeschen(td + '\' + getnamewithoutextfromfile(strpas(pakmaform.ProjektFullFileName)) + '.ved');
      if rpakma_zuerst_laden.Enabled and rpakma_zuerst_laden.Checked then pakmaform.projektoptionen.was_zuerst_laden := cspakma;
			if rvisedit_zuerst_laden.Enabled and rvisedit_zuerst_laden.Checked then pakmaform.projektoptionen.was_zuerst_laden := csvisedit;
      if rbeim_laden_fragen.Enabled and rbeim_laden_fragen.Checked then pakmaform.projektoptionen.was_zuerst_laden := csfragen;
    end;
  end;
end;

procedure Tspeichernform.rkeinviseditClick(Sender: TObject);
begin
  rpakma_zuerst_laden.Enabled := not rkeinvisedit.Checked;
  rvisedit_zuerst_laden.Enabled := not rkeinvisedit.Checked;
  rbeim_laden_fragen.Enabled := not rkeinvisedit.Checked;
  ipakma_zuerst_laden.Visible := rpakma_zuerst_laden.Enabled;
  ivisedit_zuerst_laden.Visible := rvisedit_zuerst_laden.Enabled;
  ibeim_laden_fragen.Visible := rbeim_laden_fragen.Enabled;
  if rkeinvisedit.Checked then ivisedit.Canvas.copyrect(rect(0,0,16,16), visedit_bmp.canvas, classes.rect(16,0,32,16))
  else ivisedit.Canvas.copyrect(rect(0,0,16,16), visedit_bmp.canvas, classes.rect(0,0,16,16));
  if rKeinVisEdit.Checked then cFilter.ItemIndex := 0 else cFilter.ItemIndex := 1;
  cFilterChange(Self);
	edateichange(self);
end;

procedure Tspeichernform.FormCreate(Sender: TObject);
begin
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

procedure Tspeichernform.cruntimeClick(Sender: TObject);
begin
	if (runtime_bmp <> nil) and not runtime_bmp.Empty then
  if cruntime.Checked then iruntime.Canvas.copyrect(rect(0,0,16,16), runtime_bmp.canvas, classes.rect(0,0,16,16))
  else iruntime.Canvas.copyrect(rect(0,0,16,16), runtime_bmp.canvas, classes.rect(16,0,32,16));
end;

procedure Tspeichernform.FormActivate(Sender: TObject);
begin
  raktuellesvisedit.Enabled := FileExists(td + '\' + getnamewithoutextfromfile(strpas(Pakmaform.projektfullfilename)) + '.ved');
	raktuellesvisedit.Checked := pakmaform.projektoptionen.visedit;
  rkeinvisedit.Checked := not pakmaform.projektoptionen.visedit;
end;

procedure Tspeichernform.cdateiClick(Sender: TObject);
begin
  edatei.Text := getnamefromfile(cdatei.filename);
end;

procedure Tspeichernform.cverzeichnisClick(Sender: TObject);
begin
  cverzeichnischange(self);
end;

end.
