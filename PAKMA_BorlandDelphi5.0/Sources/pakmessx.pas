unit pakmessx;

interface

uses classes, cport, messcom, pakconst, sysutils, pakglob, fpakedit, paksave, dialogs, msutils, controls, windows, mousemeasure, CASSYSerial, forms;

const
	max_wertarray = 65535;
	max_import_spalten = 50;
	max_cassy = 8;
	max_anzahl_messungen = 16000;

	cassy_s_error = 0;

	cassy_s_u_meter = 110;
	cassy_s_U100V = 111;
	cassy_s_U30V = 112;
	cassy_s_U10V = 113;
	cassy_s_U3V = 114;
	cassy_s_U1V = 115;
	cassy_s_U300mV = 116;

	cassy_s_a_meter = 120;
	cassy_s_I3A = 121;
	cassy_s_I1A = 122;
	cassy_s_I300mA = 123;
	cassy_s_I100mA = 124;

	cassy_s_zaehlen = 140;

	cassy_s_vor_rueck = 160;

	mess_modus_i = 0;
	mess_modus_f = 1;

	trigger_off = 0;
	trigger_rising = 1;
	trigger_falling = 2;
	trigger_both = 3;

type
	TMessValue = record
		case Integer of
			0: (wparam: Longint;
				lparam: Longint);
			1: (rparam: Real48);
			2: (XY: TPoint);
	end;

	TCassyValue = array[1..2] of Real48;

	pwertarray = ^twertarray;
	twertarray = array[0..max_wertarray - 1] of Real48;

	PPointArray = ^TPointArray;
	TPointArray = array[0..max_wertarray - 1] of TPoint;

	PCassyArray = ^TCassyArray;
	TCassyArray = array[0..max_wertarray - 1] of TCassyValue;

var
	serielle_werte: array[1..4] of record
		daten: array[1..8] of record
			anzahl, zaehler: Longint;
			werte: pwertarray;
		end;
		vorb_daten: Byte;
		zugewiesen: Boolean;
	end;

	serielleMaus_werte: array[1..4] of record
		daten: array[1..8] of record
			anzahl, zaehler: Longint;
			werte: PPointArray;
		end;
		vorb_daten: Byte;
		zugewiesen: Boolean;
		Treiber: TMouseMeasure;
	end;

	import_werte: record
		spalten: array[1..max_import_spalten] of record
			vorb_daten: Byte;
			daten: array[1..8] of record
				anzahl, zaehler: Longint;
				werte: pwertarray;
			end;
		end;
		dateidaten: TStringList;
		SkipRows: Longint;
		dateizeile: Longint;
		spaltenanzahl: Integer;
		zugewiesen: (izNicht, izDatei, izAblage);
		Seperator: String;
	end;

	cassy_werte: array[1..max_cassy] of record
		daten_u_meter: array[1..8] of record
			anzahl, zaehler: Longint;
			werte: PCassyArray;
			raw: Boolean;
		end;
		daten_zaehlen: array[1..8] of record
			anzahl, zaehler: Longint;
			werte: PCassyArray;
		end;
		CounterStarted: array[1..2] of Boolean;
		altZaehler: array[1..2] of Cardinal;
		altZeit: array[1..2] of Cardinal;
		Intervall: Integer;
		Range: array[1..2] of Integer;
		RangeMode: Integer;
		vorb_daten: Byte;
		zugewiesen: Boolean;
	end;

	AutoCassyS: Boolean;
	AutoCassySOK: Boolean;
	CassySUSB: Boolean;
	CassySComPort: Integer;
	Repro: Boolean;
	MessModus: Integer;
	AnzahlMessungen: Integer;
	FortlaufendeAufnahme: Boolean;
	TriggerValue: Real;
	TriggerDirection: Integer;

function InitDevices(Modus: Byte): Boolean;
procedure ResetDevices;
procedure FreeDevices;
procedure SaveOldDeviceData(DeleteAll: Boolean);

function InitSeriell(modus: Byte): Boolean;
procedure ResetSeriell;
procedure FreeSeriell;
procedure SetSeriellAblage(ComPort, Vorb_Daten: Integer);
procedure GetSeriellValue(ComPort: Integer);
procedure SaveOldSeriellData(DeleteAll: Boolean);

function InitSeriellMaus(modus: Byte): Boolean;
procedure ResetSeriellMaus;
procedure FreeSeriellMaus;
procedure SetSeriellMausInterval(ComPort, Interval: Integer);
procedure SetSeriellMausComPort(ComPort: Integer);
procedure SetSeriellMausAblage(ComPort, Vorb_Daten: Integer);
procedure GetSeriellMausValue(ComPort: Integer);

function InitImport(modus: Byte): Boolean;
procedure ResetImport;
procedure SetImportAblage(vorb_daten: Integer);
procedure NewLineImport(SkipRows: Integer);
procedure GetImportValue(Spalte: Integer);

procedure CheckCassyDLL;

function InitCassy(Modus: Byte): Boolean;
procedure ResetCassy;
procedure FreeCassy;
procedure SetCassyInterval(Modus, Interval: Integer);
procedure SetCassyAblage(Vorb_Daten: Integer);
procedure SetCassyMBereich(Range, Input: Integer);
procedure SetCassyValue(Input: Integer);
procedure GetCassyValue(Input: Integer);
procedure SetReproCassy(Reproduktion: Boolean);
procedure SetAnzahlMessungenCassy(Anzahl: Integer);
procedure SetTriggerCassy(Value: Real; Direction: Integer);

implementation

uses pakmain;

var CassyDriver: TCassySerial;
		CassyDLLFound: Boolean;

procedure CancelInit(ErrorString: string; CoreList: TStringList);
begin
	messagedlg(ErrorString, mtError, [mbOK], 0);
	pakmaform.mprogrammeditorclick(pakmaform);
	pakmaform.ewindow.formactivate(pakmaform);
	if Assigned(CoreList) then CoreList.Free;
end;

procedure CancelCore(ErrorString: String);
begin
	messagedlg(ErrorString, mtError, [mbOK], 0);
	pakmaform.bstopclick(pakmaform);
	hkern := 0;
	pakmaform.mprogrammeditorclick(pakmaform);
	pakmaform.ewindow.formactivate(pakmaform);
	exit;
end;

function InitDevices(Modus: Byte): Boolean;
var InitOK: Boolean;
begin
	Repro := False;
	MessModus := mess_modus_i;
	AnzahlMessungen := 1000;
	FortlaufendeAufnahme := False;
	TriggerValue := 0;
	TriggerDirection := trigger_off;
	InitOK := InitSeriell(Modus);
	if InitOK then InitOK := InitSeriellMaus(Modus);
	if InitOK then InitOK := InitImport(Modus);
	if InitOK then InitOK := InitCassy(Modus);
	if not InitOK then FreeDevices;
	InitDevices := InitOK;
end;

procedure ResetDevices;
begin
	ResetSeriell;
	ResetSeriellMaus;
	ResetImport;
	ResetCassy;
end;

procedure FreeDevices;
begin
	FreeSeriell;
	FreeSeriellMaus;
	FreeCassy;
end;

procedure SaveOldDeviceData(DeleteAll: Boolean);
begin
	SaveOldSeriellData(DeleteAll);
end;


function InitSeriell(modus: Byte): Boolean;
var
	liste: TStringList;
	zaehler, zaehler2, deviceport: Longint;
	devicepos, stringpos: Byte;
	devicestring: String;
	comdevice: tcomdevice;
begin
	with pakmaform do
	begin
		freecomdevices;
		for zaehler := 1 to 4 do serielle_werte[zaehler].zugewiesen := False;
		InitSeriell := True;
		if fileexists(kernprogramm_editorfile) then
		begin
			Liste := MergeCoreLists;
			for zaehler := 0 to liste.Count - 1 do
			begin
				devicepos := pos('SERIELL', uppercase(del_comment(liste[zaehler])));
				if (devicepos <> 0) and ((devicepos = 1) or (liste[zaehler][devicepos - 1] = ' ')) then
				begin
					devicepos := devicepos + pos('(', copy(liste[zaehler], devicepos + length('SERIELL'), length(liste[zaehler]) - devicepos - length('SERIELL') + 1));
					stringpos := pos('''', copy(liste[zaehler], devicepos + length('SERIELL') + 1,length(liste[zaehler]) - devicepos - length('SERIELL')));
					deviceport := vali(trim(copy(liste[zaehler], devicepos + length('SERIELL'), pos(',', copy(liste[zaehler], devicepos + length('SERIELL'), length(liste[zaehler]) - devicepos - length('SERIELL'))) - 1)));
					devicestring := copy(liste[zaehler], devicepos + stringpos + length('SERIELL') + 1,pos('''', copy(liste[zaehler],
						devicepos + stringpos + length('SERIELL') + 2,length(liste[zaehler]) - stringpos - devicepos - length('SERIELL') - 1)));
					if not (deviceport in [1..4]) then
					begin
						InitSeriell := False;
						CancelInit('Das serielle Gerät "' + devicestring + '" soll einem ungültigen COM-Port (' + stri(deviceport) + ') zugewiesen werden! Bitte überprüfen.', liste);
						exit;
					end
					else if serielle_werte[deviceport].zugewiesen then
					begin
						InitSeriell := False;
						CancelInit('Das serielle Gerät "' + devicestring + '" soll dem bereits einem anderen Gerät zugewiesenen COM-Port ' + stri(deviceport) + ' zugewiesen werden! Bitte überprüfen.',liste);
						exit;
					end
					else
					begin
						serielle_werte[deviceport].zugewiesen := True;
						serielle_werte[deviceport].vorb_daten := 0;
						for zaehler2 := 1 to 8 do serielle_werte[deviceport].daten[zaehler2].zaehler := 0;
						if modus = id_start_original then
						begin
							if not deviceexists(devicestring) then
							begin
								InitSeriell := False;
								CancelInit('Das serielle Gerät "' + devicestring + '" ist nicht korrekt eingerichtet! Bitte überprüfen.', liste);
								exit;
							end
							else
							begin
								comdevice := setcomdevice(deviceport, devicestring);
								if comdevice = NIL then
								begin
									InitSeriell := False;
									CancelInit('Das serielle Gerät "' + devicestring + '" soll einem ungültigen COM-Port (' + stri(deviceport) + ') zugewiesen werden! Bitte überprüfen.', liste);
									exit;
								end
								else
								begin
									initcomdevice(deviceport);
								end;
							end;
						end;
					end;
				end;
			end;
			liste.Free;
		end;
	end;
end;

procedure ResetSeriell;
var pz, pz2: Integer;
begin
	for pz := 1 to 4 do
	begin
		serielle_werte[pz].zugewiesen := False;
		serielle_werte[pz].vorb_daten := 0;
		for pz2 := 1 to 8 do
		begin
			serielle_werte[pz].daten[pz2].zaehler := 0;
			serielle_werte[pz].daten[pz2].anzahl := 0;
			if serielle_werte[pz].daten[pz2].werte <> NIL then dispose(serielle_werte[pz].daten[pz2].werte);
			serielle_werte[pz].daten[pz2].werte := NIL;
		end;
	end;
end;

procedure FreeSeriell;
begin
	try
		FreeComDevices;
	except on Exception do end;
end;

procedure SetSeriellAblage(ComPort, Vorb_Daten: Integer);
begin
	with pakmaform do
	begin
		comport := maximum(1,minimum(4,ComPort));
		if serielle_werte[comport].zugewiesen = False then
		begin
			CancelCore('Für den COM-Port ' + stri(comport) + ' soll eine Ablage ausgewählt werden, obwohl ihm kein serielles Gerät zugewiesen wurde! Bitte überprüfen.');
			exit;
		end
		else
		begin
			Vorb_Daten :=	maximum(1,minimum(8,Vorb_Daten));
			serielle_werte[comport].vorb_daten := Vorb_Daten;
			if compiliert = id_start_original then
			begin
				if serielle_werte[comport].daten[Vorb_Daten].werte = NIL then new(serielle_werte[comport].daten[Vorb_Daten].werte);
				serielle_werte[comport].daten[Vorb_Daten].anzahl := 0;
			end;
			serielle_werte[comport].daten[Vorb_Daten].zaehler := 0;
		end;
	end;
end;

procedure GetSeriellValue(ComPort: Integer);
var
	Value: TMessValue;
begin
	if hkern <> 0 then with pakmaform do
	begin
		comport := maximum(1,minimum(4,ComPort));
		if serielle_werte[comport].zugewiesen = False then
		begin
			CancelCore('Am COM-Port ' + stri(comport) + ' soll ein Meßwert eingelesen werden, obwohl ihm kein serielles Gerät zugewiesen wurde! Bitte überprüfen.');
			exit;
		end
		else
		begin
			if serielle_werte[comport].vorb_daten = 0 then
			begin
				serielle_werte[comport].vorb_daten := 1;
				if compiliert = id_start_original then
				begin
					if serielle_werte[comport].daten[1].werte = NIL then new(serielle_werte[comport].daten[1].werte);
					serielle_werte[comport].daten[1].anzahl := 0;
				end;
				serielle_werte[comport].daten[1].zaehler := 0;
			end;
			if compiliert = id_start_original then
			begin
				Value.rparam := getcomvalue(comport);
				if serielle_werte[comport].daten[serielle_werte[comport].vorb_daten].anzahl < max_wertarray then
					serielle_werte[comport].daten[serielle_werte[comport].vorb_daten].werte[serielle_werte[comport].daten[serielle_werte[comport].vorb_daten].anzahl] := Value.rparam;
				inc(serielle_werte[comport].daten[serielle_werte[comport].vorb_daten].anzahl);
			end
			else
			begin
				if (serielle_werte[comport].daten[serielle_werte[comport].vorb_daten].zaehler < max_wertarray) and (serielle_werte[comport].daten[serielle_werte[comport].vorb_daten].zaehler <
					serielle_werte[comport].daten[serielle_werte[comport].vorb_daten].anzahl) then Value.rparam :=
						serielle_werte[comport].daten[serielle_werte[comport].vorb_daten].werte[serielle_werte[comport].daten[serielle_werte[comport].vorb_daten].zaehler]
				else Value.rparam := 0;
				inc(serielle_werte[comport].daten[serielle_werte[comport].vorb_daten].zaehler);
			end;
			sendmessage(hkern, wm_kern_getcomvalue_receive, Value.wparam, Value.lparam);
		end;
	end;
end;

procedure SaveOldSeriellData(DeleteAll: Boolean);
var pz, pz2: integer;
		Exists: Boolean;
begin
	for pz := 1 to 4 do for pz2 := 1 to 8 do if serielle_werte[pz].daten[pz2].anzahl <> 0 then Exists := True;
	if not DeleteAll and Exists then speichere_serielle_messdaten(td + '\smestmp.alt', True);
end;


function InitSeriellMaus(modus: Byte): Boolean;
var
	liste: TStringList;
	zaehler, zaehler2, deviceport: Longint;
	devicepos: Byte;
begin
	with pakmaform do
	begin
		FreeSeriellMaus;
		for zaehler := 1 to 4 do serielleMaus_werte[zaehler].zugewiesen := False;
		InitSeriellMaus := True;
		if fileexists(kernprogramm_editorfile) then
		begin
			Liste := MergeCoreLists;
			for zaehler := 0 to liste.Count - 1 do
			begin
				devicepos := pos('MAUS_SERIELL', uppercase(del_comment(liste[zaehler])));
				if (devicepos <> 0) and ((devicepos = 1) or (liste[zaehler][devicepos - 1] = ' ')) then
				begin
					devicepos := devicepos + pos('(', copy(liste[zaehler], devicepos + length('MAUS_SERIELL'), length(liste[zaehler]) - devicepos - length('MAUS_SERIELL') + 1));
					deviceport := vali(trim(copy(liste[zaehler], devicepos + length('MAUS_SERIELL'), pos(')', copy(liste[zaehler], devicepos + length('MAUS_SERIELL'), length(liste[zaehler]) - devicepos - length('MAUS_SERIELL') + 1)) - 1)));
					if not (deviceport in [1..4]) then
					begin
						InitSeriellMaus := False;
						CancelInit('Die serielle Maus soll einem ungültigen COM-Port (' + stri(deviceport) + ') zugewiesen werden! Bitte überprüfen.', liste);
						exit;
					end
					else if not serielleMaus_werte[deviceport].zugewiesen then
					begin
						serielleMaus_werte[deviceport].zugewiesen := True;
						serielleMaus_werte[deviceport].vorb_daten := 0;
						for zaehler2 := 1 to 8 do serielleMaus_werte[deviceport].daten[zaehler2].zaehler := 0;
						if modus = id_start_original then
						begin
							serielleMaus_werte[deviceport].Treiber := TMouseMeasure.Create(Pakmaform, NO_INTERVAL, deviceport);
							if not serielleMaus_werte[deviceport].Treiber.Initialized then
							begin
								InitSeriellMaus := False;
								try
									serielleMaus_werte[deviceport].Treiber.Free;
									serielleMaus_werte[deviceport].Treiber := nil;
								except on Exception do end;
								CancelInit('Die serielle Maus soll einem ungültigen COM-Port (' + stri(deviceport) + ') zugewiesen werden! Bitte überprüfen.', liste);
								exit;
							end;
						end;
					end;
				end;
			end;
			liste.Free;
		end;
	end;
end;

procedure ResetSeriellMaus;
var pz, pz2: Integer;
begin
	for pz := 1 to 4 do
	begin
		serielleMaus_werte[pz].zugewiesen := False;
		serielleMaus_werte[pz].vorb_daten := 0;
		for pz2 := 1 to 8 do
		begin
			serielleMaus_werte[pz].daten[pz2].zaehler := 0;
			serielleMaus_werte[pz].daten[pz2].anzahl := 0;
			if serielleMaus_werte[pz].daten[pz2].werte <> NIL then dispose(serielleMaus_werte[pz].daten[pz2].werte);
			serielleMaus_werte[pz].daten[pz2].werte := NIL;
		end;
	end;
end;

procedure FreeSeriellMaus;
var pz: Integer;
begin
	for pz := 1 to 4 do if serielleMaus_werte[pz].Treiber <> nil then
	try
		serielleMaus_werte[pz].Treiber.Free;
		serielleMaus_werte[pz].Treiber := nil;
	except on Exception do end;
end;

procedure SetSeriellMausInterval(ComPort, Interval: Integer);
begin
	with pakmaform do
	begin
		if compiliert <> id_start_original then Exit;
		comport := maximum(1,minimum(4,ComPort));
		if serielleMaus_werte[comport].zugewiesen = False then
		begin
			CancelCore('Für den COM-Port ' + stri(comport) + ' soll das Mess-Intervall geändert werden, obwohl ihm keine serielle Maus zugewiesen wurde! Bitte überprüfen.');
			exit;
		end
		else serielleMaus_werte[comport].Treiber.Interval := Interval;
	end;
end;

procedure SetSeriellMausComPort(ComPort: Integer);
begin
end;

procedure SetSeriellMausAblage(Comport, Vorb_Daten: Integer);
begin
	with pakmaform do
	begin
		comport := maximum(1,minimum(4,ComPort));
		if serielleMaus_werte[comport].zugewiesen = False then
		begin
			CancelCore('Für den COM-Port ' + stri(comport) + ' soll eine Ablage ausgewählt werden, obwohl ihm keine serielle Maus zugewiesen wurde! Bitte überprüfen.');
			exit;
		end
		else
		begin
			Vorb_Daten :=	maximum(1,minimum(8,Vorb_Daten));
			serielleMaus_werte[comport].vorb_daten := Vorb_Daten;
			if compiliert = id_start_original then
			begin
				if serielleMaus_werte[comport].daten[Vorb_Daten].werte = NIL then new(serielleMaus_werte[comport].daten[Vorb_Daten].werte);
				serielleMaus_werte[comport].daten[Vorb_Daten].anzahl := 0;
			end;
			serielleMaus_werte[comport].daten[Vorb_Daten].zaehler := 0;
		end;
	end;
end;

procedure GetSeriellMausValue(ComPort: Integer);
var
	Value: TMessValue;
begin
	if hkern <> 0 then with pakmaform do
	begin
		comport := maximum(1,minimum(4,ComPort));
		if serielleMaus_werte[comport].zugewiesen = False then
		begin
			CancelCore('Am COM-Port ' + stri(comport) + ' soll ein Meßwert eingelesen werden, obwohl ihm keine serielle Maus zugewiesen wurde! Bitte überprüfen.');
			exit;
		end
		else
		begin
			if serielleMaus_werte[comport].vorb_daten = 0 then
			begin
				serielleMaus_werte[comport].vorb_daten := 1;
				if compiliert = id_start_original then
				begin
					if serielleMaus_werte[comport].daten[1].werte = NIL then new(serielleMaus_werte[comport].daten[1].werte);
					serielleMaus_werte[comport].daten[1].anzahl := 0;
				end;
				serielleMaus_werte[comport].daten[1].zaehler := 0;
			end;
			if compiliert = id_start_original then
			begin
				try
					serielleMaus_werte[comport].Treiber.GetValues(Value.XY.X, Value.XY.Y);
				except on Exception do end;
				if serielleMaus_werte[comport].vorb_daten = 0 then Exit;
				if serielleMaus_werte[comport].daten[serielleMaus_werte[comport].vorb_daten].anzahl < max_wertarray then
					serielleMaus_werte[comport].daten[serielleMaus_werte[comport].vorb_daten].werte[serielleMaus_werte[comport].daten[serielleMaus_werte[comport].vorb_daten].anzahl] := Value.XY;
				inc(serielleMaus_werte[comport].daten[serielleMaus_werte[comport].vorb_daten].anzahl);
			end
			else
			begin
				if (serielleMaus_werte[comport].daten[serielleMaus_werte[comport].vorb_daten].zaehler < max_wertarray) and (serielleMaus_werte[comport].daten[serielleMaus_werte[comport].vorb_daten].zaehler <
					serielleMaus_werte[comport].daten[serielleMaus_werte[comport].vorb_daten].anzahl) then Value.XY :=
						serielleMaus_werte[comport].daten[serielleMaus_werte[comport].vorb_daten].werte[serielleMaus_werte[comport].daten[serielleMaus_werte[comport].vorb_daten].zaehler]
				else Value.XY := Point(0, 0);
				inc(serielleMaus_werte[comport].daten[serielleMaus_werte[comport].vorb_daten].zaehler);
			end;
			sendmessage(hkern, wm_kern_getseriellmausvalue_receive, Value.wparam, Value.lparam);
		end;
	end;
end;


function InitImport(modus: Byte): Boolean;
var
	liste: TStringList;
	zaehler, zaehler2, zaehler3, alt_spaltenanzahl: Longint;
	importpos, stringpos, seperatorpos: Byte;
	filename, zeile: String;
	comdevice: tcomdevice;
begin
	with Pakmaform do
	begin
		import_werte.zugewiesen := izNicht;
		alt_spaltenanzahl := import_werte.spaltenanzahl;
		if modus = id_start_original then import_werte.spaltenanzahl := 0;
		initimport := True;
		if fileexists(kernprogramm_editorfile) then
		begin
			Liste := MergeCoreLists;
			for zaehler := 0 to liste.Count - 1 do
			begin
				importpos := pos('IMPORT', uppercase(del_comment(liste[zaehler])));
				if (importpos <> 0) and ((importpos = 1) or (liste[zaehler][importpos - 1] = ' ')) then
				begin
					importpos := importpos + pos('(', copy(liste[zaehler], importpos + length('IMPORT'), length(liste[zaehler]) - importpos - length('IMPORT') + 1));
					stringpos := pos('''', copy(liste[zaehler], importpos + length('IMPORT'), length(liste[zaehler]) - importpos + 1 - length('IMPORT')));
					filename := copy(liste[zaehler], importpos + stringpos + length('IMPORT'), pos('''', copy(liste[zaehler],
						importpos + stringpos + length('IMPORT') + 1,length(liste[zaehler]) - stringpos - importpos - length('IMPORT'))));
					if pos(':', filename) = 0 then
					begin
						if filename[1] <> '\' then filename := '\' + filename;
						if StrPas(ProjektFullFileName) = '' then filename := PD + filename
						else filename := getdirfromfile(StrPas(ProjektFullFileName)) + filename;
					end;
					if import_werte.zugewiesen = izDatei then
					begin
						initimport := False;
						CancelInit('Es wurde schon eine Meßdaten-Import-Datei angegeben. Bitte überprüfen!', liste);
						exit;
					end
					else
					begin
						for zaehler3 := 1 to max_import_spalten do
						begin
							import_werte.spalten[zaehler3].vorb_daten := 0;
							for zaehler2 := 1 to 8 do import_werte.spalten[zaehler3].daten[zaehler2].zaehler := 0;
						end;
						if not fileexists(filename) then
						begin
							if modus = id_start_original then
							begin
								initimport := False;
								import_werte.zugewiesen := izNicht;
								CancelInit('Die Meßdaten-Import-Datei "' + filename + '" konnte nicht gefunden werden. Bitte überprüfen!', liste);
								exit;
							end
							else import_werte.zugewiesen := izAblage;
						end
						else
						begin
							import_werte.zugewiesen := izDatei;
							import_werte.dateidaten.loadfromfile(filename);
							import_werte.dateizeile := 0;
							zeile := import_werte.dateidaten[0];
							import_werte.spaltenanzahl := 1;
							import_werte.Seperator := ';';
							seperatorpos := pos(import_werte.Seperator, zeile);
							if seperatorpos = 0 then import_werte.Seperator := ',';
							repeat
								seperatorpos := pos(import_werte.Seperator, zeile);
								if seperatorpos <> 0 then
								begin
									inc(import_werte.spaltenanzahl);
									zeile := copy(zeile, seperatorpos + 1,length(zeile) - seperatorpos);
								end;
							until seperatorpos = 0;
							if import_werte.spaltenanzahl > max_import_spalten then
							begin
								import_werte.dateidaten.Clear;
								initimport := False;
								CancelInit('Die Meßdaten-Import-Datei "' + filename + '" hat zu viele Spalten (' + stri(import_werte.spaltenanzahl) + ' bei maximal ' + stri(max_import_spalten)
									+ ' erlaubten Spalten). Bitte überprüfen!', liste);
								exit;
							end;
							if (alt_spaltenanzahl <> 0) and (import_werte.spaltenanzahl <> alt_spaltenanzahl) then
							begin
								if messagedlg('Die Spaltenanzahl der Meßdaten-Import-Datei "' + filename + '" hat sich von ' + stri(alt_spaltenanzahl) + ' auf ' + stri(import_werte.spaltenanzahl) +
									' Spalten geändert. Deswegen müssen alle Ablagen gelöscht werden.', mtInformation, [mbOK, mbCancel], 0) = mrOk then
								begin
									for zaehler2 := 1 to max_import_spalten do for zaehler3 := 1 to 8 do
										begin
											if import_werte.spalten[zaehler2].daten[zaehler3].werte <> NIL then dispose(import_werte.spalten[zaehler2].daten[zaehler3].werte);
											import_werte.spalten[zaehler2].daten[zaehler3].werte := NIL;
											import_werte.spalten[zaehler2].daten[zaehler3].anzahl := 0;
										end;
								end
								else
								begin
									import_werte.spaltenanzahl := alt_spaltenanzahl;
									import_werte.dateidaten.Clear;
									initimport := False;
									mprogrammeditorclick(pakmaform);
									ewindow.formactivate(pakmaform);
									liste.Free;
									exit;
								end;
							end;
						end;
					end;
				end;
			end;
			liste.Free;
		end;
	end;
end;

procedure ResetImport;
var pz, pz2: Integer;
begin
	import_werte.dateidaten.Clear;
	import_werte.SkipRows := 0;
	import_werte.dateizeile := 0;
	import_werte.spaltenanzahl := 0;
	import_werte.zugewiesen := izNicht;
	for pz := 1 to max_import_spalten do
	begin
		import_werte.spalten[pz].vorb_daten := 0;
		for pz2 := 1 to 8 do
		begin
			import_werte.spalten[pz].daten[pz2].zaehler := 0;
			import_werte.spalten[pz].daten[pz2].anzahl := 0;
			if import_werte.spalten[pz].daten[pz2].werte <> NIL then dispose(import_werte.spalten[pz].daten[pz2].werte);
			import_werte.spalten[pz].daten[pz2].werte := NIL;
		end;
	end;
end;

procedure SetImportAblage(vorb_daten: Integer);
var
	zaehler: Integer;
begin
	with pakmaform do
	begin
		if import_werte.zugewiesen = izNicht then
		begin
			CancelCore('Für die Meßdaten-Import-Datei soll eine Ablage ausgewählt werden, obwohl sie nicht geladen wurde! Bitte überprüfen.');
			exit;
		end
		else
		begin
			vorb_daten := maximum(1,minimum(8,vorb_daten));
			for zaehler := 1 to import_werte.spaltenanzahl do import_werte.spalten[zaehler].vorb_daten := vorb_daten;
			if import_werte.zugewiesen = izDatei then
			begin
				for zaehler := 1 to import_werte.spaltenanzahl do
				begin
					if import_werte.spalten[zaehler].daten[vorb_daten].werte = NIL then new(import_werte.spalten[zaehler].daten[vorb_daten].werte);
					import_werte.spalten[zaehler].daten[vorb_daten].anzahl := 0;
				end;
			end;
			for zaehler := 1 to import_werte.spaltenanzahl do import_werte.spalten[zaehler].daten[vorb_daten].zaehler := 0;
		end;
	end;
end;

procedure NewLineImport(SkipRows: Integer);
begin
	if (import_werte.SkipRows = SkipRows) then inc(import_werte.dateizeile)
	else Inc(import_werte.SkipRows);
end;

procedure GetImportValue(Spalte: Integer);
type
	tvalue = record
		case Integer of
			0: (wparam: Longint;
				lparam: Longint);
			1: (rparam: Real48);
	end;
var
	Value: tvalue;
begin
	if hkern <> 0 then with pakmaform do
	begin
		spalte := maximum(1,minimum(max_import_spalten, Spalte));
		if import_werte.zugewiesen = izNicht then
		begin
			CancelCore('Aus der Meßdaten-Import-Datei soll ein Meßwert eingelesen werden, obwohl sie nicht geladen wurde! Bitte überprüfen.');
			exit;
		end
		else
		begin
			if spalte > import_werte.spaltenanzahl then
			begin
				CancelCore('Aus der Meßdaten-Import-Datei soll ein Meßwert von Spalte ' + stri(spalte) + ' eingelesen werden, obwohl diese Datei nur ' +
					stri(import_werte.spaltenanzahl) + ' Spalten hat! Bitte überprüfen.');
				exit;
			end;
			if import_werte.spalten[spalte].vorb_daten = 0 then
			begin
				import_werte.spalten[spalte].vorb_daten := 1;
				if import_werte.zugewiesen = izDatei then
				begin
					if import_werte.spalten[spalte].daten[1].werte = NIL then new(import_werte.spalten[spalte].daten[1].werte);
					import_werte.spalten[spalte].daten[1].anzahl := 0;
				end;
				import_werte.spalten[spalte].daten[1].zaehler := 0;
			end;
			if import_werte.zugewiesen = izDatei then
			begin
				if import_werte.dateizeile >= import_werte.dateidaten.Count then Value.rparam := 0
				else Value.rparam := valr(wertx(Import_Werte.Seperator, import_werte.dateidaten[import_werte.dateizeile], spalte));
				if import_werte.spalten[spalte].daten[import_werte.spalten[spalte].vorb_daten].anzahl < max_wertarray then
					import_werte.spalten[spalte].daten[import_werte.spalten[spalte].vorb_daten].werte[import_werte.spalten[spalte].daten[import_werte.spalten[spalte].vorb_daten].anzahl] := Value.rparam;
				inc(import_werte.spalten[spalte].daten[import_werte.spalten[spalte].vorb_daten].anzahl);
			end
			else
			begin
				if (import_werte.spalten[spalte].daten[import_werte.spalten[spalte].vorb_daten].zaehler < max_wertarray) and (import_werte.spalten[spalte].daten[import_werte.spalten[spalte].vorb_daten].zaehler <
					import_werte.spalten[spalte].daten[import_werte.spalten[spalte].vorb_daten].anzahl) then Value.rparam :=
						import_werte.spalten[spalte].daten[import_werte.spalten[spalte].vorb_daten].werte[import_werte.spalten[spalte].daten[import_werte.spalten[spalte].vorb_daten].zaehler]
				else Value.rparam := 0;
				inc(import_werte.spalten[spalte].daten[import_werte.spalten[spalte].vorb_daten].zaehler);
			end;
			sendmessage(hkern, wm_kern_getimportvalue_receive, Value.wparam, Value.lparam);
		end;
	end;
end;

procedure CheckCassyDLL;
var CassyDLLHandle: THandle;
		GetDeviceID: function: ShortString;
		GetVersion: function: Real;
		Version: Real;
begin
	CassyDLLFound := False;
	CassyDLLHandle := LoadLibrary('PakCassy.dll');
	if CassyDLLHandle <> 0 then
	begin
		@GetDeviceID := GetProcAddress(CassyDLLHandle, 'GetDeviceID');
		if Assigned(GetDeviceID) then
		begin
			if GetDeviceID = 'CASSY-S für PAKMA' then
			begin
				Version := 4.92;
				@GetVersion := GetProcAddress(CassyDLLHandle, 'GetVersion');
				if Assigned(GetVersion) then
					if GetVersion >= Version then CassyDLLFound := True;
			end;
		end;
		FreeLibrary(CassyDLLHandle);
	end;
	Pakmaform.mCassySEinstellungen.Visible := CassyDLLFound;
end;

function InitCassy(Modus: Byte): Boolean;
var
	liste: TStringList;
	zaehler: Longint;
	devicepos: Byte;
	CassyUsed, InitCassyOK: Boolean;
	pz, pz2: Integer;

	function InitCassyNr(CassyPos: Integer): Boolean;
	var
		zaehler2: Longint;
	begin
		InitCassyNr := True;
		cassy_werte[CassyPos].vorb_daten := 0;
		cassy_werte[CassyPos].Intervall := 0;
		for zaehler2 := 1 to 8 do cassy_werte[CassyPos].daten_u_meter[zaehler2].zaehler := 0;
		for zaehler2 := 1 to 8 do cassy_werte[CassyPos].daten_zaehlen[zaehler2].zaehler := 0;
		for zaehler2 := 1 to 2 do cassy_werte[CassyPos].CounterStarted[zaehler2] := False;
		if modus = id_start_original then
		begin
			if CassyDriver.CASSYs[CassyPos] = cNone then
			begin
				if (CassyPos = 1) and CassyUsed then
				begin
					InitCassyNr := False;
					CancelInit('Es ist kein CASSY-S-Gerät angeschlossen! Bitte überprüfen.', nil);
				end;
				exit;
			end;
			if CassyDriver.CASSYs[CassyPos] <> cSensor then
			begin
				InitCassyNr := False;
				CancelInit('Das CASSY-S-Gerät an der Position ' + stri(CassyPos) + ' wird von ' + PAKMAName + ' nicht unterstützt! Bitte schließen Sie ein Sensor-CASSY-S an Position ' + stri(CassyPos) + ' an.', nil);
				exit;
			end;
		end;
		cassy_werte[CassyPos].zugewiesen := True;
	end;

begin
	with pakmaform do
	begin
		FreeCassy;
		InitCassyOK := True;
		CassyUsed := False;
		if fileexists(kernprogramm_editorfile) then
		begin
			Liste := MergeCoreLists;
			for zaehler := 0 to liste.Count - 1 do
			begin
				devicepos := pos('CASSY_S', uppercase(del_comment(liste[zaehler])));
				if (del_comment(liste[zaehler])[devicepos + length('CASSY_S')] <> '_') and (devicepos <> 0) and ((devicepos = 1) or (liste[zaehler][devicepos - 1] = ' ')) then
				begin
					CassyUsed := true;
					break;
				end;
			end;
			liste.Free;
		end;
		if modus = id_start_original then AutoCassySOK := False;
		if CassyUsed and not CassyDLLFound and (Modus = id_start_original) then
		begin
			InitCassy := False;
			CancelInit('Diese ' + PakmaName + '-Installation kann keine Messungen mit CASSY-S-Geräten durchführen. Eine Erweiterung für die Unterstützung von CASSY-S-Geräten ist aber möglich. Weitere Informationen finden Sie auf http://www.pakma.de.', nil);
			exit;
		end;
		if CassyUsed or AutoCassyS or (modus <> id_start_original) then
		begin
			CassyDriver := TCassySerial.Create(nil);
			CassyDriver.USB := CassySUSB;
			if not CassySUSB then CassyDriver.CommPort := 'COM' + stri(CassySComPort);
			for zaehler := 1 to max_cassy do if InitCassyOK then InitCassyOK := InitCassyNr(zaehler);
			if modus = id_start_original then AutoCassySOK := AutoCassyS and (CassyDriver.CASSYs[1] = cSensor) and CassyDLLFound;
		end;
	end;
	InitCassy := InitCassyOK;
end;

procedure ResetCassy;
var pz, pz2: Integer;
begin
	for pz := 1 to max_cassy do
	begin
		cassy_werte[pz].zugewiesen := False;
		cassy_werte[pz].vorb_daten := 0;
		cassy_werte[pz].Intervall := 0;
		for pz2 := 1 to 2 do
		begin
			cassy_werte[pz].Range[pz2] := cassy_s_U10V;
			cassy_werte[pz].CounterStarted[pz2] := false;
		end;
		cassy_werte[pz].RangeMode := cassy_s_u_meter;
		for pz2 := 1 to 8 do
		begin
			cassy_werte[pz].daten_u_meter[pz2].zaehler := 0;
			cassy_werte[pz].daten_u_meter[pz2].anzahl := 0;
			if cassy_werte[pz].daten_u_meter[pz2].werte <> NIL then dispose(cassy_werte[pz].daten_u_meter[pz2].werte);
			cassy_werte[pz].daten_u_meter[pz2].werte := NIL;
			cassy_werte[pz].daten_zaehlen[pz2].zaehler := 0;
			cassy_werte[pz].daten_zaehlen[pz2].anzahl := 0;
			if cassy_werte[pz].daten_zaehlen[pz2].werte <> NIL then dispose(cassy_werte[pz].daten_zaehlen[pz2].werte);
			cassy_werte[pz].daten_zaehlen[pz2].werte := NIL;
		end;
	end;
end;

procedure FreeCassy;
var pz: Integer;
begin
	if Assigned(CassyDriver) then
	begin
		CassyDriver.Free;
		CassyDriver := nil;
	end;
end;

procedure SetCassyInterval(Modus, Interval: Integer);
var Nr: Integer;
		remaining: double;
		n: cardinal;
begin
	MessModus := Modus;
	if (Interval < 1000) and (MessModus <> mess_modus_f) then
	begin
		CancelCore('Für ein CASSY-S-Gerät soll ein Mess-Intervall kleiner als 10ms gewählt werden (' + stri(Interval div 100) + 'ms). Bitte überprüfen.');
		exit;
	end;
	if (Interval < 1) and (MessModus <> mess_modus_f) then
	begin
		CancelCore('Für ein CASSY-S-Gerät soll für den fortlaufenden Modus ein Mess-Intervall kleiner als 10µs gewählt werden (' + stri(Interval * 10) + 'µs). Bitte überprüfen.');
		exit;
	end;
	if compiliert = id_start_original then
		for Nr := 1 to 8 do
		begin
			cassy_werte[Nr].Intervall := Interval;
			if cassy_werte[nr].RangeMode in [cassy_s_zaehlen, cassy_s_vor_rueck] then
			begin
				if CassyDriver.CASSYs[Nr] = cSensor then
				begin
					CassyDriver.ResetTimer(Nr, 0, tmCounter, True, 0, 0, teFalling, teOff);
					CassyDriver.ResetTimer(Nr, 1, tmCounter, True, 0, 0, teFalling, teOff);
				end;
				cassy_werte[nr].AltZaehler[1] := 0;
				cassy_werte[nr].AltZaehler[2] := 0;
				cassy_werte[nr].AltZeit[1] := GetTickCount;
				cassy_werte[nr].AltZeit[2] := GetTickCount;
			end;
		end;
end;

procedure SetCassyAblage(Vorb_Daten: Integer);
var Nr: Integer;
begin
	with pakmaform do
	begin
		for Nr := 1 to max_cassy do if cassy_werte[Nr].zugewiesen then
		begin
			Vorb_Daten :=	maximum(1,minimum(8,Vorb_Daten));
			cassy_werte[Nr].vorb_daten := Vorb_Daten;
			if compiliert = id_start_original then
			begin
				if cassy_werte[Nr].daten_u_meter[Vorb_Daten].werte = NIL then new(cassy_werte[Nr].daten_u_meter[Vorb_Daten].werte);
				cassy_werte[Nr].daten_u_meter[Vorb_Daten].anzahl := 0;
				if cassy_werte[Nr].daten_zaehlen[Vorb_Daten].werte = NIL then new(cassy_werte[Nr].daten_zaehlen[Vorb_Daten].werte);
				cassy_werte[Nr].daten_zaehlen[Vorb_Daten].anzahl := 0;
			end;
			cassy_werte[Nr].daten_u_meter[Vorb_Daten].zaehler := 0;
			cassy_werte[Nr].daten_zaehlen[Vorb_Daten].zaehler := 0;
		end;
	end;
end;

procedure SetCassyMBereich(Range, Input: Integer);
var Nr: Integer;
begin
	if (Range in [cassy_s_u_meter, cassy_s_a_meter, cassy_s_zaehlen, cassy_s_vor_rueck]) and (Input = 0) then
	begin
		for Nr := 1 to 8 do if cassy_werte[Nr].zugewiesen then
		begin
			cassy_werte[Nr].RangeMode := Range;
			if Range in [cassy_s_zaehlen, cassy_s_vor_rueck] then
			begin
				for Input := 1 to 2 do
				begin
					if not cassy_werte[Nr].CounterStarted[Input] then
					begin
						cassy_werte[Nr].CounterStarted[Input] := True;
						if compiliert = id_start_original then
							case Range of
								cassy_s_zaehlen:
								begin
									if CassyDriver.CASSYs[Nr] = cSensor then	CassyDriver.ResetTimer(Nr, Input - 1, tmCounter, True, 0, 0, teFalling, teOff);
									cassy_werte[nr].altZaehler[Input] := 0;
									cassy_werte[nr].altZeit[Input] := GetTickCount;
									cassy_werte[Nr].Intervall := 0;
								end;
								cassy_s_vor_rueck:
								begin
									if CassyDriver.CASSYs[Nr] = cSensor then
									begin
										CassyDriver.ResetTimer(Nr, 0, tmCounter, True, 0, 0, teFalling, teOff);
										CassyDriver.ResetTimer(Nr, 1, tmCounter, True, 0, 0, teFalling, teOff);
									end;
									cassy_werte[nr].AltZaehler[1] := 0;
									cassy_werte[nr].AltZaehler[2] := 0;
									cassy_werte[nr].altZeit[1] := GetTickCount;
									cassy_werte[nr].altZeit[2] := GetTickCount;
									cassy_werte[Nr].Intervall := 0;
								end;
							end;
					end;
				end;
			end;
		end;
		exit;
	end;
	Nr := Maximum(1, Minimum(8, (input - 1) div 2 + 1));
	Input := (Input - 1) mod 2 + 1;
	if not cassy_werte[Nr].zugewiesen then
	begin
		CancelCore('Für das CASSY-S-Gerät an Position ' + stri(Nr) + ', Eingang ' + stri(Input) + ' soll ein Meßbereich ausgewählt werden, obwohl es nicht angeschlossen ist! Bitte überprüfen.');
		exit;
	end;
	if Range in  [cassy_s_error, cassy_s_u_meter, cassy_s_a_meter, cassy_s_zaehlen, cassy_s_vor_rueck] then
	begin
		CancelCore('Für das CASSY-S-Gerät an Position ' + stri(Nr) + ', Eingang ' + stri(Input) + ' soll ein ungültiger Meßbereich ausgewählt werden! Zulässig sind U100V, U30V, U10V, U3V, U1V, U300mV, I3A, I1A, I300mA, I100mA. Bitte überprüfen.');
	end;
	if (Input <> 1) and (Range in [cassy_s_I3A, cassy_s_I1A, cassy_s_I300mA, cassy_s_I100mA]) then
	begin
		CancelCore('Für das CASSY-S-Gerät an Position ' + stri(Nr) + ', Eingang ' + stri(Input) + ' soll für einen anderen Eingang als 1 (A) ein Strom-Meßbereich ausgewählt werden! Strom-Meßbereiche sind aber nur für Eingang 1 (A) zulässig. Bitte überprüfen.');
		exit;
	end;
	cassy_werte[Nr].Range[Input] := Range;
end;

procedure SetCassyValue(Input: Integer);
var Counter, Nr, InputNr, AnzahlGemessen, Counter2, AltAnzahl: Integer;
		CounterE, CounterF: Longint;
		Value: TCassyValue;
		CurrentTime: Cardinal;
		Trigger, TriggerVADA: Integer;
begin
	CurrentTime := GetTickCount;
	if hkern <> 0 then with pakmaform do
	begin
		if not Repro and (MessModus = mess_modus_f) and (compiliert = id_start_original) then
		begin
			FortlaufendeAufnahme := True;
			for Counter := 1 to (Input - 1) div 2 + 1 do
			begin
				Nr := maximum(1,minimum(max_cassy, Counter));
				case TriggerDirection of
					trigger_off: Trigger := TrigOff;
					trigger_rising: Trigger := TrigA + TrigRising;
					trigger_falling: Trigger := TrigA + TrigFalling;
					//trigger_both: Trigger := TrigA + TrigRising + TrigFalling;
				end;
				case cassy_werte[1].Range[1] of
					cassy_s_U100V: TriggerVADA := CassyDriver.VADA(TriggerValue, mr100V);
					cassy_s_U30V: TriggerVADA := CassyDriver.VADA(TriggerValue, mr30V);
					cassy_s_U10V: TriggerVADA := CassyDriver.VADA(TriggerValue, mr10V);
					cassy_s_U3V: TriggerVADA := CassyDriver.VADA(TriggerValue, mr3V);
					cassy_s_U1V: TriggerVADA := CassyDriver.VADA(TriggerValue, mr1V);
					cassy_s_U300mV: TriggerVADA := CassyDriver.VADA(TriggerValue, mr03V);
					cassy_s_I3A: TriggerVADA := CassyDriver.VADA(TriggerValue, mr3A);
					cassy_s_I1A: TriggerVADA := CassyDriver.VADA(TriggerValue, mr1A);
					cassy_s_I300mA: TriggerVADA := CassyDriver.VADA(TriggerValue, mr03A);
					cassy_s_I100mA: TriggerVADA := CassyDriver.VADA(TriggerValue, mr01A);
				end;
				CassyDriver.ResetOscilloscope(Nr, cassy_werte[Nr].Intervall / 100000, AnzahlMessungen, Trigger, TriggerVADA);
			end;
			CassyDriver.StartOscilloscope(0);
			while (CassyDriver.OscilloscopeCounter[1] < AnzahlMessungen) and (CassyDriver.OscilloscopeStatus <> osStopped) do
			begin
				Application.ProcessMessages;
				if not FortlaufendeAufnahme then exit;
			end;
			FortlaufendeAufnahme := False;
		end;
		for Counter := 1 to (Input - 1) div 2 + 1 do
		begin
			Nr := maximum(1,minimum(max_cassy, Counter));
			if not cassy_werte[Nr].zugewiesen then
			begin
				CancelCore('Mit dem CASSY-S-Gerät an Position ' + stri(Nr) + ' soll eine Messung durchgeführt werden, obwohl es nicht angeschlossen ist! Bitte überprüfen.');
				exit;
			end;
			if cassy_werte[Nr].vorb_daten = 0 then SetCassyAblage(1);
			if not Repro then
			begin
				if MessModus <> mess_modus_f then
				begin // kein Repro, i
					if compiliert = id_start_original then
					begin
						try
							case cassy_werte[Nr].RangeMode of
								cassy_s_u_meter, cassy_s_a_meter:
								begin
									for InputNr := 1 to Minimum(2, Input - (Nr - 1) * 2) do
									begin
										case cassy_werte[Nr].Range[InputNr] of
											cassy_s_U100V: Value[InputNr] := CassyDriver.Inputs[Nr, InputNr - 1, mr100V];
											cassy_s_U30V: Value[InputNr] := CassyDriver.Inputs[Nr, InputNr - 1, mr30V];
											cassy_s_U10V: Value[InputNr] := CassyDriver.Inputs[Nr, InputNr - 1, mr10V];
											cassy_s_U3V: Value[InputNr] := CassyDriver.Inputs[Nr, InputNr - 1, mr3V];
											cassy_s_U1V: Value[InputNr] := CassyDriver.Inputs[Nr, InputNr - 1, mr1V];
											cassy_s_U300mV: Value[InputNr] := CassyDriver.Inputs[Nr, InputNr - 1, mr03V];
											cassy_s_I3A: Value[InputNr] := CassyDriver.Inputs[Nr, InputNr - 1, mr3A];
											cassy_s_I1A: Value[InputNr] := CassyDriver.Inputs[Nr, InputNr - 1, mr1A];
											cassy_s_I300mA: Value[InputNr] := CassyDriver.Inputs[Nr, InputNr - 1, mr03A];
											cassy_s_I100mA: Value[InputNr] := CassyDriver.Inputs[Nr, InputNr - 1, mr01A];
										end;
									end;
									if cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].anzahl < max_wertarray then
										cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].werte[cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].anzahl] := Value;
									inc(cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].anzahl);
									// Sensor-Box-Messungen
								end;
								cassy_s_zaehlen:
								begin
									for InputNr := 1 to Minimum(2, Input - (Nr - 1) * 2) do
									begin
										if cassy_werte[Nr].CounterStarted[InputNr] then
										begin
											CounterE := CassyDriver.TimerCounterCounters[Nr, InputNr - 1];
											if cassy_werte[Nr].Intervall = 0 then Value[InputNr] := CounterE - cassy_werte[Nr].AltZaehler[InputNr]
											else Value[InputNr] := (CounterE - cassy_werte[Nr].AltZaehler[InputNr]) / (CurrentTime - cassy_werte[Nr].AltZeit[InputNr]) * cassy_werte[Nr].Intervall / 100;
											cassy_werte[Nr].AltZaehler[InputNr] := CounterE;
											cassy_werte[Nr].AltZeit[InputNr] := CurrentTime;
										end;
									end;
									if cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].anzahl < max_wertarray then
										cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].werte[cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].anzahl] := Value;
									inc(cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].anzahl);
								end;
								cassy_s_vor_rueck:
								begin
									InputNr := 1;
									if cassy_werte[Nr].CounterStarted[1] then
									begin
										CounterE := CassyDriver.TimerCounterCounters[Nr, 0];
										CounterF := CassyDriver.TimerCounterCounters[Nr, 1];
										if cassy_werte[Nr].Intervall = 0 then Value[1] := CounterE - cassy_werte[Nr].AltZaehler[1] - CounterF + cassy_werte[Nr].AltZaehler[2]
										else Value[1] := (CounterE - cassy_werte[Nr].altZaehler[1] - CounterF + cassy_werte[Nr].AltZaehler[2]) / (CurrentTime - cassy_werte[Nr].AltZeit[1]) * cassy_werte[Nr].Intervall / 100;
										Value[2] := Value[1];
										cassy_werte[Nr].AltZaehler[1] := CounterE;
										cassy_werte[Nr].AltZaehler[2] := CounterF;
										cassy_werte[Nr].AltZeit[1] := CurrentTime;
										cassy_werte[Nr].AltZeit[2] := CurrentTime;
									end;
									if cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].anzahl < max_wertarray then
										cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].werte[cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].anzahl] := Value;
									inc(cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].anzahl);
								end;
							end;
						except on Exception do CancelCore('Beim Messen mit dem CASSY-S-Gerät an Position ' + stri(Nr) + ', Eingang ' + stri(InputNr) + ' ist ein Fehler aufgetreten! Bitte überprüfen.');
						end;
					end;
					case cassy_werte[Nr].RangeMode of
						cassy_s_u_meter, cassy_s_a_meter: inc(cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].zaehler);
						cassy_s_zaehlen, cassy_s_vor_rueck: inc(cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].zaehler);
					end;
				end
				else // kein Repro, f
				begin
					if cassy_werte[Nr].RangeMode in [cassy_s_zaehlen, cassy_s_vor_rueck] then
					begin
						CancelCore('Mit dem CASSY-S-Gerät an Position ' + stri(Nr) + ', Eingang ' + stri(Input) + ' soll gezählt werden, obwohl der fortlaufendene Messmodus aktiv ist! Bitte überprüfen.');
						Exit;
					end;
					if compiliert = id_start_original then
					begin
						try
							AltAnzahl := cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].anzahl;
							for InputNr := 1 to Minimum(2, Input - (Nr - 1) * 2) do
							begin
								cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].anzahl := AltAnzahl;
								AnzahlGemessen := CassyDriver.FillOscilloscopeArray(Nr, InputNr - 1, 0, AnzahlMessungen, 1);
								for Counter2 := 0 to AnzahlGemessen - 1 do
								begin
									case cassy_werte[Nr].Range[InputNr] of
										cassy_s_U100V: Value[InputNr] := CassyDriver.ADVA(CassyDriver.OscilloscopeArray[Counter2], mr100V);
										cassy_s_U30V: Value[InputNr] := CassyDriver.ADVA(CassyDriver.OscilloscopeArray[Counter2], mr30V);
										cassy_s_U10V: Value[InputNr] := CassyDriver.ADVA(CassyDriver.OscilloscopeArray[Counter2], mr10V);
										cassy_s_U3V: Value[InputNr] := CassyDriver.ADVA(CassyDriver.OscilloscopeArray[Counter2], mr3V);
										cassy_s_U1V: Value[InputNr] := CassyDriver.ADVA(CassyDriver.OscilloscopeArray[Counter2], mr1V);
										cassy_s_U300mV: Value[InputNr] := CassyDriver.ADVA(CassyDriver.OscilloscopeArray[Counter2], mr03V);
										cassy_s_I3A: Value[InputNr] := CassyDriver.ADVA(CassyDriver.OscilloscopeArray[Counter2], mr3A);
										cassy_s_I1A: Value[InputNr] := CassyDriver.ADVA(CassyDriver.OscilloscopeArray[Counter2], mr1A);
										cassy_s_I300mA: Value[InputNr] := CassyDriver.ADVA(CassyDriver.OscilloscopeArray[Counter2], mr03A);
										cassy_s_I100mA: Value[InputNr] := CassyDriver.ADVA(CassyDriver.OscilloscopeArray[Counter2], mr01A);
									end;
									if cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].anzahl < max_wertarray then
										cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].werte[cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].anzahl][InputNr] := Value[InputNr];
									inc(cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].anzahl);
								end;
							end;
							// Sensor-Box-Messungen
							except on Exception do CancelCore('Beim Messen mit dem CASSY-S-Gerät an Position ' + stri(Nr) + ', Eingang ' + stri(InputNr) + ' ist ein Fehler aufgetreten! Bitte überprüfen.');
						end;
					end;
				end;
			end
			else // Repro
			begin
				case cassy_werte[Nr].RangeMode of
					cassy_s_u_meter, cassy_s_a_meter: inc(cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].zaehler);
					cassy_s_zaehlen, cassy_s_vor_rueck: inc(cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].zaehler);
				end;
			end;
		end;
	end;
end;

procedure GetCassyValue(Input: Integer);
var Value: TMessValue;
		Nr: Integer;
begin
	if hkern <> 0 then with pakmaform do
	begin
		Nr := maximum(1, minimum(max_cassy, (Input - 1) div 2 + 1));
		Input := (Input - 1) mod 2 + 1;
		if not cassy_werte[Nr].zugewiesen then
		begin
			CancelCore('Von dem CASSY-S-Gerät an Position ' + stri(Nr) + ', Eingang ' + stri(Input) + ' soll ein Meßwert gelesen werden, obwohl es nicht angeschlossen ist! Bitte überprüfen.');
			exit;
		end;
		case cassy_werte[Nr].RangeMode of
			cassy_s_u_meter, cassy_s_a_meter:
				if (cassy_werte[Nr].vorb_daten > 0) and (cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].Zaehler > 0) and (cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].zaehler - 1 < max_wertarray) and
					(cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].zaehler - 1 < cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].anzahl) then
						Value.rparam := cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].werte[cassy_werte[Nr].daten_u_meter[cassy_werte[Nr].vorb_daten].zaehler - 1][Input]
				else Value.rparam := 0;
			cassy_s_zaehlen, cassy_s_vor_rueck:
				if (cassy_werte[Nr].vorb_daten > 0) and (cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].Zaehler > 0) and (cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].zaehler - 1 < max_wertarray) and
					(cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].zaehler - 1 < cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].anzahl) then
						Value.rparam := cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].werte[cassy_werte[Nr].daten_zaehlen[cassy_werte[Nr].vorb_daten].zaehler - 1][Input]
				else Value.rparam := 0;
		end;
		sendmessage(hkern, wm_kern_getcassyvalue_receive, Value.wparam, Value.lparam);
	end;
end;

procedure SetReproCassy(Reproduktion: Boolean);
var Counter: Integer;
begin
	if Reproduktion and (MessModus <> mess_modus_f) then
	begin
		CancelCore('Es sollte in den Reproduktions-Modus gewechselt werden, obwohl nicht der fortlaufende Messmodus aktiv ist.');
		Exit;
	end;
	Repro := Reproduktion;
	for Counter := 1 to max_cassy do if cassy_werte[Counter].vorb_daten <> 0 then
	begin
		cassy_werte[Counter].daten_u_meter[cassy_werte[Counter].vorb_daten].zaehler := 0;
		cassy_werte[Counter].daten_zaehlen[cassy_werte[Counter].vorb_daten].zaehler := 0;
		if not Reproduktion and (compiliert = id_start_original) then
		begin
			cassy_werte[Counter].daten_u_meter[cassy_werte[Counter].vorb_daten].anzahl := 0;
			if cassy_werte[Counter].daten_u_meter[cassy_werte[Counter].vorb_daten].werte <> NIL then dispose(cassy_werte[Counter].daten_u_meter[cassy_werte[Counter].vorb_daten].werte);
			new(cassy_werte[Counter].daten_u_meter[cassy_werte[Counter].vorb_daten].werte);
			cassy_werte[Counter].daten_zaehlen[cassy_werte[Counter].vorb_daten].anzahl := 0;
			if cassy_werte[Counter].daten_zaehlen[cassy_werte[Counter].vorb_daten].werte <> NIL then dispose(cassy_werte[Counter].daten_zaehlen[cassy_werte[Counter].vorb_daten].werte);
			new(cassy_werte[Counter].daten_zaehlen[cassy_werte[Counter].vorb_daten].werte);
		end;
	end;
end;

procedure SetAnzahlMessungenCassy(Anzahl: Integer);
begin
	if MessModus <> mess_modus_f then
	begin
		CancelCore('Es sollte die Anzahl von Messwerten gesetzt werden, obwohl nicht der fortlaufende Messmodus aktiv ist.');
		Exit;
	end;
	AnzahlMessungen := maximum(1, minimum(Anzahl, max_anzahl_messungen));
end;

procedure SetTriggerCassy(Value: Real; Direction: Integer);
begin
	TriggerValue := Value;
	TriggerDirection := Direction;
end;

end.
