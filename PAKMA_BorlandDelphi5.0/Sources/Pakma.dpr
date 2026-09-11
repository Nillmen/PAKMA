program Pakma;

uses
  Forms,
  pakmain in 'pakmain.pas' {pakmaform},
  fpakeditErweiterung in 'fpakeditErweiterung.pas' {eXwindow},
  pakglob in 'pakglob.pas',
  pakconst in 'pakconst.pas',
  fautofun in 'fautofun.pas' {autofunktionenform},
  fausgopt in 'fausgopt.pas' {d_ausgabefenster},
  fstempel in 'fstempel.pas' {d_stempeln},
  finfo in 'finfo.pas' {haupt_info},
  fneuvar in 'fneuvar.pas' {new_var},
  frename in 'frename.pas' {renameset},
  feditvar in 'feditvar.pas' {fedit_var},
  fegross in 'fegross.pas' {dlg_grossanzeige},
  feschieb in 'feschieb.pas' {dlg_schieber},
  feschalt in 'feschalt.pas' {dlg_schalter},
  fetaster in 'fetaster.pas' {dlg_taster},
  febalken in 'febalken.pas' {dlg_balkendarstellung},
  fezeiger in 'fezeiger.pas' {dlg_zeigerinstrument},
  fstart in 'fstart.pas' {startdialog},
  fpakout in 'fpakout.pas' {gedit},
  ELEMENTE in 'elemente.pas',
  pakbalk in 'pakbalk.pas',
  Relem in 'relem.pas',
  pakgraf in 'pakgraf.pas',
  paksave in 'paksave.pas',
	fpakrang in 'fpakrang.pas' {bereichsgrenzen},
  fpakvars in 'fpakvars.pas' {varwindow},
  fstrtbmp in 'fstrtbmp.pas' {bmpdialog},
  msutils in 'msutils.pas',
  pakzeig in 'pakzeig.pas',
  PakObj in 'pakobj.pas',
  fdebug in 'fdebug.pas' {debugform},
  FileCtrl,
  wintypes,
  messages,
  sysutils,
  dialogs,
  classes,
	finfodlg in 'finfodlg.pas' {info_dialog},
  ffarbe in 'ffarbe.pas' {Farbdialog},
	feigen in 'feigen.pas' {eigenschaftenform},
	paklzrw in 'paklzrw.pas',
	frpktver in 'frpktver.pas' {frPunktverbindung: TFrame},
	fpakeig in 'fpakeig.pas' {PAKMAEinstellungenForm},
	messcom in 'messcom.pas',
	fpakeing in 'fpakeing.pas' {PakmaEingebegeraetForm},
	fDeviceDialog in 'fDeviceDialog.pas' {DeviceDialog},
	foeffnen in 'foeffnen.pas' {oeffnenform},
	fspeichern in 'fspeichern.pas' {speichernform},
	fwasladen in 'fwasladen.pas' {was_zuerst_ladenform},
	anielemuebersicht in 'anielemuebersicht.pas' {animationselementeuebersichtform},
	fneueelemente in 'fneueelemente.pas' {neueelementeform},
	feigengraph in 'feigengraph.pas' {grapheneigenschaftenform},
	febenen in 'febenen.pas' {ebenenform},
	feigengitter in 'feigengitter.pas' {gitterform},
	fdelvar in 'fdelvar.pas' {fdel_var},
	AutoScaleCheckBox in 'AutoScaleCheckBox.pas',
	fpakedit in 'fpakedit.pas' {ewindow},
	fProjektBem in 'fProjektBem.pas' {ProjektBemerkungenForm},
	pakkern in 'pakkern.pas',
	pakmessx in 'pakmessx.pas',
	fCassyEinstellungen in 'fCassyEinstellungen.pas' {CassySEinstellungenForm};

{$R *.RES}

var
	pakmazaehler: Integer;
	pakma_handle, dosfenster: thandle;
	ps, visedit_zusatz, bufstring, farbtiefenstring: shortstring;
	sw: Byte;
	mehrere, netz_param, SetzeTempDir, CanStart: Boolean;
	buf, ShortTD: array[0..255] of Char;

begin
	StartEvent := OpenEvent(EVENT_ALL_ACCESS, False, 'PAKMA_Start_Event');
	if StartEvent <> 0 then
	begin
		if WaitForSingleObject(StartEvent, 0) <> WAIT_OBJECT_0 then halt;
	end
	else StartEvent := CreateEvent(nil, False, False, 'PAKMA_Start_Event');
	mehrere := False;
	for pakmazaehler := 1 to paramcount do if gross(ParamStr(pakmazaehler)) = '/DEBUG' then mehrere := True;
	for pakmazaehler := 1 to paramcount do if gross(ParamStr(pakmazaehler)) = '/MEHRERE' then mehrere := True;
	pakma_handle := FindWindow('Tpakmaform', 0);
	if pakma_handle = 0 then instanznr := 0
	else instanznr := -1;
	if mehrere then pakma_handle := 0;

	if cEvaluation then PAKMAName := 'PAKMA 2002 Demo' else PAKMAName := 'PAKMA 2002';
	Application.Title := 'PAKMA 2002';
	Application.HelpFile := 'C:\Programme\Borland\Delphi5\PAKMA\PAKHLP.HLP';
	if cEvaluation then
	begin
		if Date >= EncodeDate(2004, 6, 30) then
		begin
			MessageDlg('Diese ' + PAKMAName + 'version war nur bis zum ' + cEvaluationDateString + ' gültig. Bitte bestellen Sie die Vollversion unter http://www.pakma.de oder beim Lehrstuhl für Didaktik der Physik, Universität Würzburg.', mtInformation, [mbOK], 0);
			halt;
		end;
	end;

	pd := getdirfromfile(ParamStr(0));
	if not fileexists(pd+'\pakmess.dll') then
	begin
		MessageDlg('Die für ' + PAKMAName + ' notwendige Datei "pakmess.dll" konnte nicht gefunden werden. Bitte installieren Sie ' + PAKMAName + ' neu.', mtError, [mbOK], 0);
		halt;
	end;
	if not fileexists(pd+'\pakmath.dll') then
	begin
		MessageDlg('Die für ' + PAKMAName + ' notwendige Datei "pakmath.dll" konnte nicht gefunden werden. Bitte installieren Sie ' + PAKMAName + ' neu.', mtError, [mbOK], 0);
		halt;
	end;
//	SetzeTempDir := stringtoboolean(getinistring('PAKMA.INI', 'SetzeTempDir', '0'));
	GetTempPath(256, buf);
	td := StrPas(buf);
	if (length(td) > 0) and (td[length(td)] = '\') then td := copy(td, 1, length(td) - 1);
	td := td + '\PAKTemp';

(*	if SetzeTempDir then td := getinistring('PAKMA.INI', 'TempDir', td) else
	begin
		StrPCopy(buf, pd[1] + ':\');
		if  GetDriveType(buf) = DRIVE_FIXED then td := pd + '\temp'
		else
		begin
			GetTempPath(256, buf);
			td := StrPas(buf);
			if td[length(td)] = '\' then td := copy(td, 1, length(td) - 1);
			td := td + '\PAKTemp';
		end;
	end;
	if td[length(td)] = '\' then td := copy(td, 1, length(td) - 1);*)

	if not DirectoryExists(td) then CreateDir(td);
	strpcopy(buf, td);
	getshortpathname(buf, ShortTD, 255);
	netz := stringtoboolean(getinistring('PAKMA.INI', 'Netz', '0'));
	if not netz then WriteIniString('PAKMA.INI', 'TempDir', strpas(ShortTD));
	compiler_vorhanden := fileexists(pd + '\tpcw.exe');

	for pakmazaehler := 1 to paramcount do if gross(ParamStr(pakmazaehler)) = '/NETZ' then netz_param := True;
	if netz_param and not netz then
		if messagedlg('Der Parameter "/Netz" wird von dieser PAKMA-Version nicht mehr unterstützt. Stattdessen wird dieser Eintrag jetzt in der PAKMA.ini-Datei gespeichert. Soll ' + PAKMAName + ' ab jetzt immer in der Netzversion starten?',
			mtConfirmation, [mbYes, mbNo], 0) = idYes then
		begin
			netz := True;
			writeinistring('PAKMA.INI', 'Netz', '1');
		end;
	//	for pakmazaehler:=1 to paramcount do if gross(paramstr(pakmazaehler))='/NETZ' then netz:=true;

	//	ps:=GetiniString('PAKMA.ini','Pakma aktiv','Nein');
	//	if (ps='Ja') or (copy(ps,1,7)='Antwort') then
	ps := '';
	if (paramcount > 0) and (ParamStr(1) >= 'A') then for pakmazaehler := 1 to Length(ParamStr(1)) do
		if ParamStr(1)[pakmazaehler] = '/' then ps := ps + '\' else ps := ps + ParamStr(1)[pakmazaehler];
	if pakma_handle <> 0 then
	begin
		for pakmazaehler := 1 to paramcount do if gross(ParamStr(pakmazaehler)) = '/VISEDIT' then visedit_zusatz := ' /VISEDIT'
		else visedit_zusatz := '';
		//		if not netz then writeinistring('PAKMA.ini','Pakma aktiv','Ja');
		if (paramcount > 0) and (ParamStr(1) >= 'A') then if not netz then writeiniString('PAKMA.ini', 'Zu ladendes Projekt', ps + visedit_zusatz);

		SetForegroundWindow(pakma_handle);
		showwindow(pakma_handle, sw_restore);
		BringWindowToTop(pakma_handle);
		SetFocus(pakma_handle);
		sendmessage(pakma_handle, wm_pakma2pakma, 0,0);
(*		pakmazaehler:=0;
		repeat
			inc(pakmazaehler);
			ps:=GetiniString('PAKMA.ini','Pakma aktiv','Nein');
			if copy(ps,1,7)='Antwort' then
			begin
				pakma_existiert:=true;
				pakma_handle:=vali(copy(ps,10,length(ps)-9));
			end;
		until pakma_existiert or (pakmazaehler=1000);*)

		//		if not netz then writeinistring('PAKMA.ini','Pakma aktiv','Ja');

		SetEvent(StartEvent);
		CloseHandle(StartEvent);
		halt;
	end
	else
	begin
		wartezeit := 50;//vali(getinistring('PAKMA.INI','Wartezeit','4000')); {&SB121: neu}

		InitConst;

		sw := 255;
		repeat
			dec(sw);
			f_keine := rgb(sw, sw, sw);
		until f_keine <> f_weiss;
		f_schwarz := rgb(0,0,0);
		f_weiss := rgb(255,255,255);
		f_blau := rgb(0,0,255);
		f_rot := rgb(255,0,0);
		f_gruen := rgb(0,127,0);
		f_gelb := rgb(255,255,0);
		f_tuerkis := rgb(0,255,255);
		f_violett := rgb(255,0,255);
		sw := 0;
		repeat
			inc(sw);
			f_fast_schwarz := rgb(sw, sw, sw);
		until f_fast_schwarz <> f_schwarz;

		Paint_Akt_Schieber := NIL;
		ignore_defwnd := False;

		New(Feld, Init_Varfeld(1));
		New(VarlistFeld, Init_Varfeld(0));

(*	sprachdatei := getinistring('PAKMA.INI', 'Pakma Sprachdatei', 'deutsch.spr');
	if lade_sprachdatei(sprachdatei,sprachliste)<>id_ok then
	if lade_sprachdatei(pd+'\deutsch.spr',sprachliste)=id_ok then
	begin
		messagedlg('The language-file "'+getnamefromfile(sprachdatei)+'" could not be found or is corrupted. The German language-file will be used instead.',mterror,[mbok],0);
		sprachdatei:=pd+'\deutsch.spr';
	end
	else
	begin
		messagedlg('Since both the language-file "'+getnamefromfile(sprachdatei)+'" and the German language-file could not be found or are corrupted, PAKMA can not be executed. Please get at least the German language-file called "deutsch.spr"!',mterror,[mbok],0);
		halt;
	end;
		if not netz then writeinistring('PAKMA.ini', 'Pakma Sprachdatei', sprachdatei);*)
		farbtiefenstring := getIniString('PAKMA.INI', 'Automatischer_Farbtiefenwechsel', '');
		if farbtiefenstring = '' then
			if messagedlg(
				'Soll bei jedem Start von ' + PAKMAName + ' die Farbtiefe automatisch (momentan auf 16 Bit) umgestellt werden, damit ' + PAKMAName + ' schneller läuft? Nach dem Beenden von ' + PAKMAName + ' wird jeweils die ursprüngliche Farbtiefe wieder eingestellt.',
				mtConfirmation, [mbYes, mbNo], 0) = idYes then farbtiefenstring := '1'
			else farbtiefenstring := '0';
		auto_farbtiefe := stringtoboolean(farbtiefenstring);
		bitsperpixel := vali(getIniString('PAKMA.INI', 'Farbtiefe', '16'));
		if not netz then
		begin
			writeinistring('PAKMA.INI', 'Automatischer_Farbtiefenwechsel', farbtiefenstring);
			writeinistring('PAKMA.INI', 'Farbtiefe', stri(bitsperpixel));
		end;
	Application.CreateForm(Tpakmaform, pakmaform);
  Application.CreateForm(Tdebugform, debugform);
  Application.CreateForm(Tautofunktionenform, autofunktionenform);
	Application.CreateForm(Td_ausgabefenster, d_ausgabefenster);
  Application.CreateForm(Td_stempeln, d_stempeln);
	Application.CreateForm(Thaupt_info, haupt_info);
  Application.CreateForm(Tnew_var, new_var);
  Application.CreateForm(Trenameset, renameset);
  Application.CreateForm(Tfedit_var, fedit_var);
  Application.CreateForm(Tdlg_grossanzeige, dlg_grossanzeige);
  Application.CreateForm(Tdlg_schieber, dlg_schieber);
  Application.CreateForm(Tdlg_schalter, dlg_schalter);
  Application.CreateForm(Tdlg_taster, dlg_taster);
  Application.CreateForm(Tdlg_balkendarstellung, dlg_balkendarstellung);
  Application.CreateForm(Tdlg_zeigerinstrument, dlg_zeigerinstrument);
  Application.CreateForm(Tstartdialog, startdialog);
  Application.CreateForm(Tbmpdialog, bmpdialog);
  Application.CreateForm(Tinfo_dialog, info_dialog);
  Application.CreateForm(TFarbdialog, Farbdialog);
  Application.CreateForm(TPAKMAEinstellungenForm, PAKMAEinstellungenForm);
  Application.CreateForm(TPakmaEingebegeraetForm, PakmaEingebegeraetForm);
  Application.CreateForm(TDeviceDialog, DeviceDialog);
  Application.CreateForm(Toeffnenform, oeffnenform);
  Application.CreateForm(Tspeichernform, speichernform);
  Application.CreateForm(Twas_zuerst_ladenform, was_zuerst_ladenform);
  Application.CreateForm(TDeviceDialog, DeviceDialog);
  Application.CreateForm(Tanimationselementeuebersichtform, animationselementeuebersichtform);
  Application.CreateForm(Tneueelementeform, neueelementeform);
  Application.CreateForm(Tgrapheneigenschaftenform, grapheneigenschaftenform);
  Application.CreateForm(Tebenenform, ebenenform);
  Application.CreateForm(Tgitterform, gitterform);
  Application.CreateForm(Teigenschaftenform, eigenschaftenform);
  Application.CreateForm(Tfdel_var, fdel_var);
  Application.CreateForm(TProjektBemerkungenForm, ProjektBemerkungenForm);
  Application.CreateForm(TCassySEinstellungenForm, CassySEinstellungenForm);
  Application.Run;
	end;
end.
