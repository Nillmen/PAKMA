unit fpakedit;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, pakconst, pakglob, pakobj, msutils, elemente, ExtCtrls, Buttons,
  ComCtrls;

const 
  sccomment = 1;
  scpakma = 2;
	sckeyword = 3;
	scdefault = 4;
	scsymbol = 5;
	scnumber = 6;
	scquoted = 7;
	scselected = 8;
	befehlebreite = 220;

type
	TStrukt = (ST_empty, ST_begin, ST_if, ST_then, ST_for, ST_for_to,
		ST_while, ST_repeat, ST_case, ST_case_of, ST_case_else,
		ST_bracket, ST_index, st_var);
	tcolors = record
		fore: array[0..10] of tcolor;
		back: array[0..10] of tcolor;
	end;
	pstrings = ^TStrings;

	PEditorAutoFunktionen = ^TEditorAutoFunktionen;
	TEditorAutoFunktionen = record
		autoindent,
		autokompr,
		autosyntax,
		autoassignments,
		autoinstrformat: Boolean;
	end;

	Tewindow = class(TForm)
		Label1: TLabel;
		bbefehle: TSpeedButton;
		BevelVertikal: TBevel;
		cnormale_befehle: TListBox;
		lnormale_befehle: TLabel;
		lvariablen: TLabel;
    cvariablen: TListBox;
    bevelvariablen: TBevel;
		suchendialog: TFindDialog;
    meditortext: TRichEdit;
		ersetzendialog: TReplaceDialog;
		bnormale_befehle: TSpeedButton;
		bvariablen: TSpeedButton;
    bevelmess_befehle: TBevel;
		lmess_befehle: TLabel;
    cmess_befehle: TListBox;
		bmess_befehle: TSpeedButton;
		bOK: TButton;
    bAbbruch: TButton;
    procedure FormCreate(Sender: TObject);
		procedure FormActivate(Sender: TObject);
    procedure FormDeactivate(Sender: TObject);
		procedure FormClose(Sender: TObject; var Action: TCloseAction);
		procedure FormCloseQuery(Sender: TObject; var CanClose: Boolean);
		procedure meditortextChange(Sender: TObject);
    procedure meditortextKeyPress(Sender: TObject; var Key: Char);
		procedure meditortextKeyDown(Sender: TObject; var Key: Word;
      Shift: TShiftState);
    procedure bbefehleClick(Sender: TObject);
		procedure FormResize(Sender: TObject);
    procedure cnormale_befehleDblClick(Sender: TObject);
    procedure cvariablenDblClick(Sender: TObject);
		procedure cnormale_befehleKeyUp(Sender: TObject; var Key: Word;
      Shift: TShiftState);
		procedure cvariablenKeyUp(Sender: TObject; var Key: Word;
			Shift: TShiftState);
		procedure suchendialogFind(Sender: TObject);
    procedure suchendialogShow(Sender: TObject);
		procedure suchendialogClose(Sender: TObject);
    procedure ersetzendialogFind(Sender: TObject);
    procedure ersetzendialogReplace(Sender: TObject);
		procedure meditortextKeyUp(Sender: TObject; var Key: Word;
      Shift: TShiftState);
    procedure meditortextSelectionChange(Sender: TObject);
		procedure bnormale_befehleClick(Sender: TObject);
		procedure cmess_befehleDblClick(Sender: TObject);
		procedure cmess_befehleKeyUp(Sender: TObject; var Key: Word;
			Shift: TShiftState);
		procedure bmess_befehleClick(Sender: TObject);
		procedure bvariablenClick(Sender: TObject);
		procedure bOKClick(Sender: TObject);
		procedure bAbbruchClick(Sender: TObject);
	private
		suchendialog_showing: Boolean;
		procedure SetzeScroller;
    { Private-Deklarationen }
	public
		AutoFunktionen: TEditorAutoFunktionen;
		colors: tcolors;
		strukt_stack: array[1..255] of TStrukt;
		stack_pos: Integer;
		procedure Check_msgfile;
		procedure Display_Message(message: String; pos_s, pos_e: Integer);
		procedure Getlines(var curr_line, prev_line, next_line: String);
		procedure writeline(line: String; linenr: Longint);
		function Indent(curr_line, prev_line: String): String;
		function Check_brackets(line: String): Boolean;
		function Check_parentheses(line: String): Boolean;
		function Check_syntax(zeile: String): Boolean;
		function check_strukt(zeile: String; zeilennr: Longint): Boolean;
		function Check(var zeile: String; zeilennr: Longint): Boolean;
		procedure showfinddialog;
		procedure findnext;
		procedure showreplacedialog;
		{ Public-Deklarationen }
	end;

function FirstPos(such1, such2, zeile: String): Byte;
function kompr(zeile: String): String;
function engkompr(zeile: String): String;
function del_comment(str: String): String;
function convert_assignment(line: String): String;
function convert_instrformat(line, prev_line, next_line: String; linenr: Longint; var new_prev_line: String): String;
function Check_Schieber(zeile: String): String;
function del_strings(str: String): String;
procedure create_wrk(EditorAutoFunktionen: PEditorAutoFunktionen; autofunktionen: String);
procedure autocreate_schieber;

	//var	ewindow: Tewindow;

implementation

uses pakmain, paksave, fpakrang, fpakvars, fdebug, clipbrd, fpakout;

{$R *.DFM}

function FirstPos(such1, such2, zeile: String): Byte;
var
	pos1, pos2: Byte;
begin
	pos1 := POS(such1, zeile);
	pos2 := POS(such2, zeile);
	if ((pos1 < pos2) and (pos1 > 0)) or (pos2 = 0) then FirstPos := pos1
	else FirstPos := pos2;
end;

procedure Tewindow.FormCreate(Sender: TObject);
var
	aut: String[100];{&CK27:wird wieder gebraucht}
	p, err: Integer;{&CK27:p hinzugefÅgt}
	_str: array[0..255] of Char;
	Source: textfile;{&CK27:neue Variable}
	col: tcolors;
begin
	Datei_Kopieren(kernprogramm_editorfile, TD + '\editor.alt');
	left := editor_rect.left;
	top := editor_rect.top;
	suchendialog_showing := False;
	Width := editor_rect.Width;
	Height := editor_rect.Height;
	formresize(self);
	if pakmaform.entwicklungsmodus and compiler_vorhanden then Caption := 'Kernprogramm (editierbar)'
	else Caption := 'Kernprogramm (nicht editierbar)';
	meditortext.ReadOnly := not pakmaform.entwicklungsmodus or not compiler_vorhanden;
	if pakmaform.editor_befehle then
  begin
    bbefehle.down := True;
    bbefehleclick(self);
  end;
	formresize(self);
end;

procedure Tewindow.FormActivate(Sender: TObject);
var Source: TextFile;
		aut: String;
		p: Integer;
begin
	pakmaform.topausgabe := -1;
	if pakmaform.entwicklungsmodus and compiler_vorhanden then compiliert := id_nicht_compiliert;{&SB13: neu}
	aendere_hauptmenue(id_menue_editor);{&SB9: ersetzt obige ausgeklammerte Anweisung}
	if fileexists(kernprogramm_editorfile) then meditortext.Lines.loadfromfile(kernprogramm_editorfile);
	meditortext.selstart := pakmaform.editor_cursorpos;
	SetzeScroller;
	meditortext.selstart := pakmaform.editor_cursorpos;
	AutoFunktionen.Autoindent := True;
	AutoFunktionen.Autokompr := True;
	AutoFunktionen.Autosyntax := True;
	AutoFunktionen.Autoassignments := True;
	AutoFunktionen.Autoinstrformat := True;
	assignfile(Source, editor_wrkfile);{&CK27:Prozedur erweitert / Anfang}
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then
  begin
		repeat
			readln(Source, aut);
      p := pos('Editor-Einstellungen', aut);
      if p > 0 then
      begin
        aut := COPY(aut, p + 20,25);
				AutoFunktionen.autoindent := (aut[pos('I', aut) + 1] <> '0');
				AutoFunktionen.autokompr := (aut[pos('K', aut) + 1] <> '0');
				AutoFunktionen.autosyntax := (aut[pos('S', aut) + 1] <> '0');
				AutoFunktionen.autoassignments := (aut[pos('A', aut) + 1] <> '0');
				AutoFunktionen.autoinstrformat := (aut[pos('F', aut) + 1] <> '0');
      end;
		until (COPY(aut, 3,4) > '   1') or EOF(Source);
		closefile(Source);
	end;{&CK27:Ende}
	check_msgfile;
end;

procedure Tewindow.FormDeactivate(Sender: TObject);
begin
	if ModalResult = mrIgnore then exit;
	if not meditortext.ReadOnly then glob_changed := True;
	if pakmaform.entwicklungsmodus and compiler_vorhanden then
	begin
		meditortext.Lines.savetofile(kernprogramm_editorfile);
		create_wrk(@AutoFunktionen, '');
	end;
	if pakmaform.entwicklungsmodus then autocreate_schieber;
	pakmaform.editor_cursorpos := meditortext.selstart;
end;

procedure Tewindow.FormClose(Sender: TObject; var Action: TCloseAction);
begin
	if windowstate = wsnormal then
	begin
		if bbefehle.down then
		begin
			bbefehle.down := False;
			bbefehleclick(self);
			pakmaform.editor_befehle := True;
		end;
		editor_rect.left := left;
		editor_rect.top := top;
		editor_rect.Width := Width;
		editor_rect.Height := Height;
	end;
	aendere_hauptmenue(id_menue_standard);
	action := cafree;
	pakmaform.ewindow := NIL;
	if hkern <> 0 then
	begin
		pakmaform.SetFocus;
		if tabschieber[1].PtrSchieber <> NIL then if pschieber(tabschieber[1].ptrschieber).s_schieber.visible then pschieber(tabschieber[1].ptrschieber).S_Schieber.SetFocus;
	end;
end;

procedure tEWindow.Check_Msgfile;
var
	msgfile: textfile;
  line, nextline: String;{&CK33:neue Variable nextline}
  z, err: Integer;
begin
  assignfile(msgfile, editor_msgfile);
  {$I-} reset(msgfile);{$I+}
  if IOResult = 0 then
	begin
    readln(msgfile, line);
		readln(msgfile, nextline);{&CK33:neue Zeile}
		if trim(nextline) <> '' then line := line + #13 + nextline;{&CK33:neue Zeile}
		closefile(msgfile);

		datei_loeschen(editor_msgfile);{&SB117: ge‰ndert}

		val(COPY(line, 2,4), z, err);
		if err = 0 then display_message(COPY(line, 7,length(line)), z - 1,z - 1);
	end;
end;

function Check_Schieber(zeile: String): String;{&CK40a: neue Prozedur. Zweimal korrigiert}
var
	Varname: String[20];
	Varnr: String[2];
	i, p, q, s, se: Integer;
begin
  s := pos('schieber', zeile);
  se := s + 8;
  if s = 0 then 
	begin
    s := pos('schalter', zeile);
    se := s + 8 
  end;
  if s = 0 then 
	begin
		s := pos('taster', zeile);
		se := s + 6
  end;

  if (s > 0) and (zeile[se] in [' ', '(']) and not (zeile[s - 1] in ['0'..'9', '_', 'a'..'z']) then
	begin
    i := 0;
    p := pos('(', copy(zeile, s, length(zeile) - s + 1)) + s - 1;
    q := pos(')', copy(zeile, s, length(zeile) - s + 1)) + s - 1;
    Varname := trim(copy(zeile, p + 1,q - p - 1));
    if (s < p) and (p < q) then if pos(',', Varname) = 0 then repeat
          inc(i);
					if TabSchieber[i].Name = '' then TabSchieber[i].Name := Varname;
					if TabSchieber[i].Name = Varname then
					begin
						Str(i, Varnr);
						Insert('}', zeile, q);
						Insert(Varnr + '{', zeile, p + 1);
						i := Max_Schieber;
					end;
				until i = Max_Schieber;
	end;
	Check_Schieber := zeile;
end;

procedure create_wrk(EditorAutoFunktionen: PEditorAutoFunktionen; autofunktionen: String);
const cKernErweiterungInit = 'KERN_INITIALISIERUNG';
			cKernErweiterung = 'KERN_ERWEITERUNG';
var
	Source, dest: Textfile;
	rzeile, zeile, h, curr_line, prev_line, next_line, new_prev_line, Variablen: String;{&CK15}
	Count, KernCount, KernErweiterungCountInit, KernErweiterungCountAusgabe, p, Alt_p, AusgabePos: Integer;
	eof_source, KernProcedureExists: Boolean;
	Kern, KernErweiterung: TStringList;
	function Remove_tab(zeile: String): String;{&CK28:neue Funktion}
	var
		i: Integer;
	begin
		for i := 1 to length(zeile) do if zeile[i] = #9 then zeile[i] := ' ';
		Remove_tab := zeile;
	end;

	procedure Write_wrk;
	var ErweiterungsString: String;
	begin
		ErweiterungsString := ' ';
		curr_line := '';{&CK15}
		readln(Source, next_line);{&CK15}
		while not eof_source do
		begin
			if next_line = '{Kern-Erweiterung}' then
			begin
				Count := KernErweiterungCountAusgabe;
				ErweiterungsString := 'X';
			end
			else
				if next_line = '{Kern-Erweiterung-Initialisierung}' then
				begin
					Count := KernErweiterungCountInit;
					ErweiterungsString := 'I';
				end
				else INC(Count);
			STR(Maximum(1, Count): 3, h);
			h := ErweiterungsString + h;
			prev_line := curr_line;{&CK15}
			curr_line := next_line;{&CK15}
			if EOF(Source) then
			begin
				next_line := '';
				eof_source := True
			end
			{&CK15}
			else readln(Source, next_line);{&CK15}
			zeile := trim(kompr(remove_tab(del_comment(klein(convert_assignment(curr_line))))));

			if (length(zeile) > 0) and (zeile <> ';') then
			begin
				{&CK15} zeile := engkompr(convert_instrformat(zeile, prev_line, next_line, Count - 1,new_prev_line));

				repeat
					rzeile := COPY(zeile, 1,POS(';', zeile));
					if rzeile = '' then
					begin
						rzeile := zeile;
						zeile := '';
					end
					else zeile := COPY(zeile, POS(';', zeile) + 1,length(zeile));
					if (copy(rzeile, 1,4) = 'var ') and (length(zeile) > 2) then zeile := 'var ' + zeile;{&CK25:neue Zeile}
					rzeile := Check_Schieber(trim(rzeile));{&CK40b:um Check_Schieber-Aufruf erweitert}
					if length(rzeile) > 0 then writeln(dest, '{P' + h + '}' + rzeile);{&CK40b:frÅher beides in einer Zeile}
				until zeile = '';
			end;
		end;
	end;
begin
	assignfile(dest, editor_wrkfile);
	Kern := TStringList.Create;
	KernProcedureExists := False;
	if FileExists(Kernprogramm_Editorfile) then
	begin
		Kern.LoadFromFile(kernprogramm_editorfile);
		Count := 0;
		while (Count < Kern.Count) and not KernProcedureExists do
		begin
			if pos('PROCEDURE KERN', Gross(Trim(Del_Comment(Kern.Strings[Count])))) <> 0 then KernProcedureExists := True;
			Inc(Count);
		end;
	end;
	rewrite(dest);
	if EditorAutoFunktionen <> NIL then with EditorAutoFunktionen^ do
		begin
			Write(dest, '{P   1}{Editor-Einstellungen=');{&CK26:Zeile hinzugefÅgt}
			if autoindent then Write(dest, 'I1')
			else Write(dest, 'I0');{&CK26:Zeile hinzugefÅgt}
			if autokompr then Write(dest, 'K1')
			else Write(dest, 'K0');{&CK26:Zeile hinzugefÅgt}
			if autosyntax then Write(dest, 'S1')
			else Write(dest, 'S0');{&CK26:Zeile hinzugefÅgt}
			if autoassignments then Write(dest, 'A1')
			else Write(dest, 'A0');{&CK26:Zeile hinzugefÅgt}
			if autoinstrformat then Write(dest, 'F1')
			else Write(dest, 'F0');{&CK26:Zeile hinzugefÅgt}
			writeln(dest, '}');{&CK26:Zeile hinzugefÅgt}
		end
	else writeln(dest, autofunktionen);
	eof_source := False;
	for Count := 1 to Max_Schieber do TabSchieber[Count].Name := '';{&CK41:Neue Zeile. Feld PtrSchieber NICHT lîschen; sonst
			gehen nÑmlich bei laufendem Kernprogramm und Wechsel von Editor zu Ausgabefenster alle Schieber auf 0     }
	if not KernProcedureExists then
	begin
		Kern.Insert(0, 'procedure kern;begin;');
		Kern.Add('end;');
		KernCount := -1;
	end
	else KernCount := 0;
	KernErweiterung := TStringlist.Create;
	KernProcedureExists := False;
	if FileExists(kernprogramm_erweiterung_editorfile_Init) then
	begin
		KernErweiterung.LoadFromFile(kernprogramm_erweiterung_editorfile_Init);
		Count := 0;
		while (Count < KernErweiterung.Count) and not KernProcedureExists do
		begin
			if pos('PROCEDURE ' + cKernErweiterungInit, Gross(Trim(Del_Comment(KernErweiterung.Strings[Count])))) <> 0 then KernProcedureExists := True;
			Inc(Count);
		end;
	end;
	Kern.Add('{Kern-Erweiterung-Initialisierung}');
	if not KernProcedureExists then
	begin
		KernErweiterung.Insert(0, 'procedure ' + cKernErweiterungInit + ';begin;');
		KernErweiterung.Add('end;');
		KernErweiterungCountInit := -1;
	end
	else KernErweiterungCountInit := 0;
	Variablen := '';
	for Count := 0 to KernErweiterung.Count - 1 do
	begin
		Zeile := Del_Comment(KernErweiterung.Strings[Count]);
		AusgabePos := pos('AUSGABE', Gross(Zeile));
		while AusgabePos <> 0 do
		begin
			p := AusgabePos + 6;
			repeat
				Inc(p);
			until (p = Length(Zeile)) or (Zeile[p] = '(');
			if Zeile[p] = '(' then
			begin
				repeat
					Alt_p := p + 1;
					repeat
						Inc(p);
					until (p = Length(Zeile)) or (Zeile[p] = ',') or (Zeile[p] = ')');
					if (Zeile[p] = ',') or (Zeile[p] = ')') then
					begin
						Variablen := Variablen + ',' + Trim(Copy(Zeile, Alt_p, p - Alt_p));
					end;
				until (p = Length(Zeile)) or (Zeile[p] = ')');
				if Zeile[p] <> ')' then Variablen := '';
				Delete(Zeile, AusgabePos, p - AusgabePos + 1);
			end;
			AusgabePos := pos('AUSGABE', Gross(Zeile));
		end;
		Kern.Add(Zeile);
	end;
	KernProcedureExists := False;
	KernErweiterung.Clear;
	if FileExists(kernprogramm_erweiterung_editorfile_Ausgabe) then
	begin
		KernErweiterung.LoadFromFile(kernprogramm_erweiterung_editorfile_Ausgabe);
		Count := 0;
		while (Count < KernErweiterung.Count) and not KernProcedureExists do
		begin
			if pos('PROCEDURE ' + cKernErweiterung, Gross(Trim(Del_Comment(KernErweiterung.Strings[Count])))) <> 0 then KernProcedureExists := True;
			Inc(Count);
		end;
	end;
	Kern.Add('{Kern-Erweiterung}');
	if not KernProcedureExists then
	begin
		KernErweiterung.Insert(0, 'procedure ' + cKernErweiterung + ';begin;');
		KernErweiterung.Add('end;');
		KernErweiterungCountAusgabe := -1;
	end
	else KernErweiterungCountAusgabe := 0;
	Variablen := '';
	for Count := 0 to KernErweiterung.Count - 1 do
	begin
		Zeile := Del_Comment(KernErweiterung.Strings[Count]);
		AusgabePos := pos('AUSGABE', Gross(Zeile));
		while AusgabePos <> 0 do
		begin
			p := AusgabePos + 6;
			repeat
				Inc(p);
			until (p = Length(Zeile)) or (Zeile[p] = '(');
			if Zeile[p] = '(' then
			begin
				repeat
					Alt_p := p + 1;
					repeat
						Inc(p);
					until (p = Length(Zeile)) or (Zeile[p] = ',') or (Zeile[p] = ')');
					if (Zeile[p] = ',') or (Zeile[p] = ')') then
					begin
						Variablen := Variablen + ',' + Trim(Copy(Zeile, Alt_p, p - Alt_p));
					end;
				until (p = Length(Zeile)) or (Zeile[p] = ')');
				if Zeile[p] <> ')' then Variablen := '';
				Delete(Zeile, AusgabePos, p - AusgabePos + 1);
			end;
			AusgabePos := pos('AUSGABE', Gross(Zeile));
		end;
		Kern.Add(Zeile);
	end;
	KernErweiterung.Free;
	for Count := 0 to Kern.Count - 1 do
	begin
		Zeile := Kern.Strings[Count];
		if (Zeile <> '{Kern-Erweiterung}') and (Zeile <> '{Kern-Erweiterung-Initialisierung}') then
		begin
			Zeile := Del_Comment(Zeile);
			p := 0;
			AusgabePos := pos('AUSGABE', Gross(Zeile));
			while AusgabePos <> 0 do
			begin
				p := p + AusgabePos + 6;
				repeat
					Inc(p);
				until (p = Length(Zeile)) or (Zeile[p] = ')');
				if Zeile[p] = ')' then Insert(Variablen, Zeile, p);
				AusgabePos := pos('AUSGABE', Gross(Copy(Zeile, p, Length(Zeile) - p + 1)));
			end;
		end;
		Kern.Strings[Count] := Zeile;
	end;
	Kern.SaveToFile(td + '\tempX.tmp');
	Kern.Free;
	AssignFile(Source, td + '\tempX.tmp');
	Reset(Source);
	Count := KernCount;
	Write_wrk;
	closefile(Source);
	Datei_Loeschen(td + '\tempX.tmp');
	closefile(dest);
	fPakrang.check_prgfile;{&CK31:neue Zeile}
	fPakrang.Write_wrkfile;{&CK31:neue Zeile}
	Pakglob.Create_incfiles;{&CK31:neue Zeile}
	VarlistFeld^.Rekonfigurieren;{&CK31:neue Zeile}
end;

procedure Tewindow.FormCloseQuery(Sender: TObject; var CanClose: Boolean);
begin
	if ModalResult = mrOK then FormDeactivate(Self)
	else
	begin
		if pakmaform.entwicklungsmodus and compiler_vorhanden then
		begin
			Datei_Kopieren(TD + '\editor.alt', kernprogramm_editorfile);
			if fileexists(kernprogramm_editorfile) then meditortext.Lines.loadfromfile(kernprogramm_editorfile);
			create_wrk(@AutoFunktionen, '');
		end;
		if pakmaform.entwicklungsmodus then autocreate_schieber;
	end;
	CanClose := True;
	ModalResult := mrIgnore;
	Datei_Loeschen(TD + '\editor.alt');
end;

procedure tEWindow.Display_Message(message: String; pos_s, pos_e: Integer);
var 
  zaehler, anfangszeichen: Longint;
begin
	meditortext.SetFocus;
	anfangszeichen := 0;
	for zaehler := 0 to pos_s - 1 do anfangszeichen := anfangszeichen + length(meditortext.Lines[zaehler]);
	anfangszeichen := anfangszeichen + ((pos_s) * 2);
	meditortext.selstart := anfangszeichen;
	SetzeScroller;
	meditortext.selstart := anfangszeichen;
	meditortext.SelLength := length(meditortext.Lines[pos_s]);
	if trim(message) <> '' then
	begin
		messageBeep(0);
		messagedlg(message, mtInformation, [mbOK], 0);
	end;
end;

function engkompr(zeile: String): String;
var 
  c, c2: Integer;
  s, f: Boolean;
begin
  s := False;
  c := 0;
  while c < length(zeile) do
  begin
    c := c + 1;
    if zeile[c] = chr(39) then s := not s;
    if (c < length(zeile)) and (length(zeile) > 0) and (zeile[c] = ' ') and not s and
      (not ((zeile[c - 1] in ['A'..'z', '0'..'9']) and (zeile[c + 1] in ['A'..'z', '0'..'9']))) then
    begin
      c2 := c + 1;
      while (zeile[c2] = ' ') and (c2 < length(zeile)) do INC(c2);
      Delete(zeile, c, 1);
      c := c - 1;
    end;
  end;
  engkompr := zeile;
end;

function kompr(zeile: String): String;
var
  c, c2: Longint;
  s, f, k: Boolean;{&CK22: k ist neu}
begin
  s := False;
  k := False;{&CK22: neue Zeile}
  c := 0;
  while c < length(zeile) do
  begin
    c := c + 1;
    case zeile[c] of {&CK22- ...}
      chr(39): if not k then s := not s;
      '{': if not s then k := True;
      '}': if not s then k := False;
      '/': if not s and not k then c := length(zeile) + 1;
    end;
    if not s and not k then 
    begin{...&CK22:erweitert}


      {&CK22:neu} if (c < length(zeile)) and (length(zeile) > 0) and
        (((zeile[c] in [#39, ';', ',', ')', ']', '%', '$', ':']) and (zeile[c + 1] in ['A'..'z'])) or {&CK23}
        ((zeile[c] in ['A'..'z', '0'..'9']) and (zeile[c + 1] in [#39, '(']))) then insert(' ', zeile, c + 1);

      {&CK22:erweitert} if (c < length(zeile)) and (length(zeile) > 0) and (zeile[c] = ' ') and
        (not ((zeile[c - 1] in ['A'..'z', '0'..'9', #39, ',', ';', ')', ']', '%', '$', ':']){&CK23} and (zeile[c + 1] in ['A'..'z', '0'..'9', #39, '(']))) then
      begin
        c2 := c + 1;
        while (zeile[c2] = ' ') and (c2 < length(zeile)) do INC(c2);
        if (zeile[c2] <> '{') and (zeile[c2] + zeile[c2 + 1] <> '//') then 
        begin
          Delete(zeile, c, 1);
          c := c - 1;
          {&CK22: Else-Teil ÅberflÅssig, da Kommentar-Erkennung anders realisiert}
        end
      end;
    end;
  end;
  kompr := zeile;
end;

function del_comment(STR: String): String;
var 
  zeile: String;
  gefunden: Boolean;
  pos1, pos2: Integer;
begin
  zeile := str;
  repeat
    gefunden := False;
    pos1 := pos('{', zeile);
    if pos1 <> 0 then
    begin
      gefunden := True;
      pos2 := pos('}', zeile);
      if pos2 = 0 then pos2 := length(zeile);
      zeile := copy(zeile, 1,pos1 - 1) + copy(zeile, pos2 + 1,length(zeile) - pos2);
    end;
    pos1 := pos('(*', zeile);
    if pos1 <> 0 then
    begin
      gefunden := True;
      pos2 := pos('*)', zeile);
      if pos2 = 0 then pos2 := length(zeile);
      zeile := copy(zeile, 1,pos1 - 1) + copy(zeile, pos2 + 2,length(zeile) - pos2 - 1);
    end;
    pos1 := pos('//', zeile);
    if pos1 <> 0 then
    begin
      gefunden := True;
      zeile := copy(zeile, 1,pos1 - 1);
    end;
  until gefunden = False;
  del_comment := zeile;
end;

function convert_assignment(line: String): String;
var 
  count1, count2, l: Integer;
  pasline: String;{&CK10}
begin
  pasline := klein(del_strings(del_comment(line)));{&CK10}
  count1 := 0;{&CK10}
  while count1 < length(pasline) do
  {&CK10}
  begin{&CK10}
    inc(count1);{&CK10}
    if (pasline[count1] = '=') and (pasline[count1 - 1] <> ':') then
    {&CK10}
    begin
      count2 := count1 - 1;
      while count2 > 0 do
      begin
        if klein(COPY(pasline, count2 - 2,3)) = 'if ' then count2 := 0;{&CK10}
        if klein(COPY(pasline, count2 - 5,6)) = 'while ' then count2 := 0;{&CK10}
        if klein(COPY(pasline, count2 - 5,6)) = 'until ' then count2 := 0;{&CK10}
        if klein(COPY(pasline, count2 - 2,3)) = 'if(' then count2 := 0;{&CK10}
        if klein(COPY(pasline, count2 - 5,6)) = 'while(' then count2 := 0;{&CK10}
        if klein(COPY(pasline, count2 - 5,6)) = 'until(' then count2 := 0;{&CK10}
        if klein(COPY(pasline, count2 - 1,1)) = '=' then count2 := 0;{&CK10}
        if klein(COPY(pasline, count2 - 2,2)) = ':=' then count2 := 0;{&CK10}
        if klein(COPY(pasline, count2 - 4,5)) = 'then ' then count2 := 1;{&CK10}
        if klein(COPY(pasline, count2 - 4,5)) = 'else ' then count2 := 1;{&CK10}
        if klein(COPY(pasline, count2 - 1,1)) = ';' then count2 := 1;{&CK10}
        DEC(count2);
      end;
      if count2 = 0 then
      {&CK10}
      begin{&CK10}
        INSERT(':', line, count1);{&CK10}
        INSERT(':', pasline, count1);{&CK10}
      end;{&CK10}
    end;
  end;
  l := 1;{&CK24 Anfang}
  while pos('for ', copy(line, l, length(line))) > 0 do
  begin
    count1 := pos('for ', copy(line, l, length(line)));
    count2 := pos(':=', copy(line, l, length(line)));
    if (count1 > 0) and (count2 > 0) and (count1 + 4 < count2) then
    begin
      while line[count2 + l - 2] = ' ' do dec(count2);
      if not (line[count2 + l - 2] in ['$', '%', '?']) then insert('%', line, count2 + l - 1);
    end;
    l := l + count1;
  end;{&CK24 Ende}
  convert_assignment := line;{&CK10}
end;

function convert_instrformat(line, prev_line, next_line: String; linenr: Longint; var new_prev_line: String): String;
var 
  p, lp, i, l, lk: Integer;
  bra: Integer;
  komp_prev_line, komp_line, komp_commentfree_line: String;
  buffer: array[0..150] of Char;
  extrakt, extrakt2: array[2..8] of String[8];{&CK34:neue Variablen}
  no_semicolon: Boolean;
begin
  {05A4}
  komp_prev_line := klein(del_strings(del_comment(prev_line)));
  komp_line := kompr(klein(line)) + ' ';
  komp_commentfree_line := del_comment(komp_line);
  next_line := trim(kompr(klein(del_strings(del_comment(next_line))))) + ' ';{&CK39:trim hinzugefÅgt}
  l := length(komp_prev_line);
  lk := length(komp_line);
  {09A4}
  while komp_prev_line[l] = ' ' do DEC(l);{{zeigt auf abschlieﬂendes ; falls vorhanden}
  for i := 3 to 5 do extrakt[i] := klein(copy(komp_line, 1,i));{&CK34:neue Zeile}
  if (komp_prev_line[l] = ';') and (length(komp_commentfree_line) <> 0) and ((extrakt[3] = 'if ') or {&CK34:anderer Vergleichsstring}
    (extrakt[3] = 'do ') or {&CK34:anderer Vergleichsstring}
    (extrakt[3] = 'or ') or
    (extrakt[3] = 'or(') or
    (extrakt[4] = 'and ') or
    (extrakt[4] = 'and(') or
    (extrakt[4] = 'mod ') or
    (extrakt[4] = 'mod(') or
    (extrakt[4] = 'div ') or
    (extrakt[4] = 'div(') or
    (extrakt[5] = 'then ') or
    (extrakt[5] = 'else ') or
    (komp_commentfree_line[1] in ['+', '-', '*', '/', '>', '<', '='])) then
  begin
    Delete(prev_line, l, 1);
    new_prev_line := prev_line;
  end;
  komp_line := ' ' + klein(del_strings(del_comment(line))) + ' ';
  lk := length(komp_line);
  while komp_line[lk] = ' ' do dec(lk);{{Ende f¸r ';' suchen}
  l := lk - 1;{{komp_line ist vorn um ein ' ' l‰nger}
  if komp_line[lk] = ';' then dec(lk);{{setze Z‰hler auf Buchstaben}
  for i := 3 to 7 do extrakt[i] := klein(copy(komp_line, lk + 1 - i, i));{&CK34:neue Zeile}
  for i := 3 to 5 do extrakt2[i] := klein(copy(next_line, 1,i));{&CK34:neue Zeile}
  no_semicolon := True;{&CK34: Auswertung aufgeteilt; belastet Stack weniger!}
  no_semicolon := (extrakt[6] = ' begin'){&CK34:geÑnderter Vergleichsstring} or (extrakt[7] = ' repeat') or (extrakt[5] = ' then') or (extrakt[5] = ' else') or
    (extrakt[3] = ' if') or (extrakt[3] = ' of') or (extrakt[3] = ' do') or (extrakt[3] = ' or') or (extrakt[3] = ')or') or (extrakt[4] = ' and') or
    (extrakt[4] = ')and') or (extrakt[4] = ' mod') or (extrakt[4] = ')mod') or (extrakt[4] = ' div') or (extrakt[4] = ')div') or (extrakt2[3] = 'do ') or
    (extrakt2[3] = 'or ') or (extrakt2[3] = 'or(') or (extrakt2[4] = 'and ') or (extrakt2[4] = 'and(') or (extrakt2[4] = 'mod ') or (extrakt2[4] = 'mod(')
    or (extrakt2[4] = 'div ') or (extrakt2[4] = 'div(') or (extrakt2[5] = 'then ') or (extrakt2[5] = 'else ') or (komp_line[lk] in ['+', '-', '*', '/', '>', '<', '=']) or
    (next_line[1] in ['+', '-', '*', '/', '>', '<', '=']);
  if (komp_line[lk + 1] = ';') and no_semicolon then Delete(line, l, 1);
  if (komp_line[lk + 1] <> ';') and not no_semicolon and (trim(komp_line) <> '') then insert(';', line, l + 1);
  bra := 0;
  komp_line := klein(del_strings(del_comment(line)));{ohne REM/String}
  for l := 1 to length(line) do {CK37: Inhalt der FOR-Schleife umstrukturiert}
    case komp_line[l] of
      '(', '[': inc(bra);
      ')', ']': dec(bra);
      ';': if bra > 0 then line[l] := ',';
    end;
  convert_instrformat := line;
end;

function del_strings(STR: String): String;
begin
  del_strings := str;
  //
end;

procedure Tewindow.meditortextChange(Sender: TObject);
begin
  pakmaform.mAusschneiden1.Enabled := meditortext.SelLength > 0;
  pakmaform.mKopieren1.Enabled := meditortext.SelLength > 0;
  pakmaform.mEinfuegen1.Enabled := Clipboard.HasFormat(CF_Text);
  pakmaform.mAllesAuswaehlen.Enabled := meditortext.Lines.Count > 0;
  pakmaform.mSuchen.Enabled := meditortext.Lines.Count > 0;
  pakmaform.mLoeschen.Enabled := meditortext.SelLength > 0;
  pakmaform.mAllesloeschen.Enabled := meditortext.Lines.Count > 0;
  pakmaform.updatemenuitems(self);
end;

procedure tEWindow.Getlines(var curr_line, prev_line, next_line: String);
begin
  with meditortext do
  begin
    curr_line := Lines[caretpos.y];
    if caretpos.y < Lines.Count - 1 then next_line := Lines[caretpos.y + 1]
    else next_line := '';
    if caretpos.y > 0 then prev_line := Lines[caretpos.y - 1]
    else prev_line := '';
  end;
end;

procedure tEWindow.writeline(line: String; linenr: Longint);
begin
  with meditortext do Lines[linenr] := line;
end;

function tEWindow.Indent(curr_line, prev_line: String): String;
var 
  c_line: String;
  ind, neuind, Count, i, l: Integer;
  extrakt: array[2..8] of String[8];{&CK34:neue Variablen}
begin
  if length(kompr(klein(del_strings(del_comment(prev_line))))) = 0 then indent := curr_line
  else
  begin
    ind := 0;
    while (prev_line[ind + 1] = #32) and (ind < length(prev_line)) do INC(ind);
    if odd(ind) then ind := ind - 7;
    prev_line := kompr(klein(del_strings(del_comment(prev_line))));
    c_line := kompr(klein(del_comment(curr_line)));
    l := length(prev_line);
    for i := 3 to 4 do extrakt[i] := klein(copy(prev_line, l + 1 - i, i));{&CK34:neue Zeile}
    if (extrakt[3] = ' or'){&CK34:geÑnderter Vergleichsstring} or (extrakt[3] = ')or') or (extrakt[4] = ' and') or (extrakt[4] = ')and') or (extrakt[4] = ' mod') or
      (extrakt[4] = ')mod') or (extrakt[4] = ' div') or (extrakt[4] = ')div') or (prev_line[l] in ['+', '-', '*', '/', '>', '<', '=']) then ind := ind + 7;
    for i := 3 to 4 do extrakt[i] := klein(copy(c_line, 1,i));{&CK34:neue Zeile}
    if (extrakt[3] = 'or '){&CK34:geÑnderter Vergleichsstring} or (extrakt[3] = 'or(') or (extrakt[4] = 'and ') or (extrakt[4] = 'and(') or (extrakt[4] = 'mod ') or
      (extrakt[4] = 'mod(') or (extrakt[4] = 'div ') or (extrakt[4] = 'div(') or (c_line[1] in ['+', '-', '*', '/', '>', '<', '=']) then if not odd(ind) then ind := ind + 7;

    prev_line := ' ' + prev_line + ';';
    neuind := 0;
    Count := FirstPos(' ', ';', prev_line);
    while Count > 0 do
    begin
      Delete(prev_line, 1,Count);
      Count := FirstPos(' ', ';', prev_line);
      if ((COPY(prev_line, 1,5) = 'begin') and (Count = 6)) or
        ((COPY(prev_line, 1,6) = 'repeat') and (Count = 7)) or
        (COPY(prev_line, 1,5) = 'case ') then inc(neuind, 2);
      if (((COPY(prev_line, 1,3) = 'end') and (Count = 4)) or
        ((COPY(prev_line, 1,6) = 'until ')) or
        ((COPY(prev_line, 1,6) = 'until('))) and (neuind > 0) then dec(neuind, 2);
    end;
    ind := ind + neuind;
    c_line := klein(del_comment(curr_line));
    c_line := ' ' + c_line + ' ';
    neuind := 0;
    Count := FirstPos(' ', ';', c_line);
    while Count > 0 do
    begin
      Delete(c_line, 1,Count);
      Count := FirstPos(' ', ';', c_line);
      if (((COPY(c_line, 1,5) = 'begin') and (Count = 6)) or
        ((COPY(c_line, 1,6) = 'repeat') and (Count = 7)) or
        (COPY(c_line, 1,5) = 'case ')) and (ind > 0) then inc(neuind, 2);
      if ((COPY(c_line, 1,3) = 'end') and (Count = 4)) or
        (COPY(c_line, 1,6) = 'until ') or
        (COPY(c_line, 1,6) = 'until(') then if neuind > 0 then dec(neuind, 2)
        else dec(ind, 2);
    end;
    while (curr_line[1] = ' ') and (length(curr_line) > 0) do curr_line := COPY(curr_line, 2, length(curr_line) - 1);
    if ind > 0 then
    begin
      c_line := '';
      for Count := 1 to ind do c_line := c_line + ' ';
      curr_line := c_line + curr_line;
    end;
    Indent := curr_line;
  end;
end;

function tEWindow.Check_brackets(line: String): Boolean;
var 
  c, cp, ep: Integer;{&CK38a:ep}
begin
{&CK4a: die Zeile unterbindet die Struktur¸berpr¸fung von Klammern, die in
  Kommentaren/Strings stehen}
  line := del_strings(del_comment(line));
  cp := 0;
  ep := 0;{&CK38b:ep}
  for c := 1 to length(line) do case line[c] of
      '(': INC(cp);
      {&CK4b: Else-Teil bewirkt, daﬂ die Konstruktion )( als unzul‰ssig erkannt wird}
      ')': if cp > 0 then DEC(cp)
				else cp := 1000;
      '[': INC(ep);{&CK38c:neu}
      ']': if ep > 0 then DEC(ep)
        else ep := 1000;{&CK38d:neu}
    end;
  {&CK4c: Korrektur bewirkt, daﬂ auch 2 Klammern zuviel als Fehler z‰hlen}
  Check_brackets := (cp = 0) and (ep = 0);{&CK38e:ep}
end;

function tEWindow.check_parentheses(line: String): Boolean;
var 
  c, cp: Integer;
begin
  {&CK5: die Zeile unterbindet die String-‹berpr¸fung innerhalb von Kommentaren}
  line := del_comment(line);
  cp := 0;
  for c := 1 to length(line) do if line[c] = #39 then INC(cp);
  check_parentheses := cp mod 2 = 0;
end;

function tEWindow.check_syntax(zeile: String): Boolean;
const 
  forbidden: array[1..20] of String[7] = ('(=', '=)', '|=', ':=)', '(:=',
    'until|', 'if then', '()', ')(', '(|', '|)',
    'and|', '|and', 'or|', '|or', '(<', '(>', '<)',
    '>)', 'while|');
var 
  l, lp, Count: Integer;
  p: Boolean;
  line: String;
  f_test: String[7];{&CK36a: neue Zeile}
begin
  zeile := kompr(del_strings(del_comment(zeile)));{&CK32: remove_comments fehlte}
  lp := 0;
  repeat
    line := '';
    INC(lp);
    while (zeile[lp] <> ';') and (lp <= length(zeile)) do 
    begin
      line := line + zeile[lp];
      INC(lp);
    end;
{&CK2: Zwei un¸bersichtliche WHILE-Zeilen sind weggefallen, da dieselben
    Operationen von der 'trim'-Funktion in der anschlieﬂenden Zeile
    erledigt werden kˆnnen}
    line := '|' + klein(trim(line)) + '|';
    p := True;
    Count := 0;
    repeat
      inc(Count);
      f_test := forbidden[Count];
      if pos(f_test, line) > 0 then if not ((f_test[1] in ['a'..'z']) and (line[pos(f_test, line) - 1] in ['a'..'z'])){&CK36b: 2 neue Zeilen} and
          not ((f_test[length(f_test)] in ['a'..'z']) and (line[pos(f_test, line) + length(f_test)] in ['a'..'z'])) then
        begin
          p := False;
          Count := 19;
        end;
    until Count = 20;
  until (not p) or (lp >= length(zeile));
  check_syntax := p;
end;

function tEWindow.check_strukt(zeile: String; zeilennr: Longint): Boolean;
var 
  l, p, q, Count, Klammern, zaehler: Longint;
  wort, error: String;
  function pop_strukt: TStrukt;
  begin
    if stack_pos > 0 then 
    begin
      pop_strukt := strukt_stack[stack_pos];
      dec(stack_pos)
    end
    else pop_strukt := ST_empty;
  end;
  function stack_top: TStrukt;
  begin
    if stack_pos > 0 then stack_top := strukt_stack[stack_pos]
    else stack_top := ST_empty;
  end;
  procedure push_strukt(neu: TStrukt);
  begin
    if stack_pos = 255 then error := {$ifdef usa}'Structure too complex'{$else}
        {$ifdef fra}'Structure trop complexe'{$else}'Struktur zu komplex'{$endif}{$endif}
    else 
    begin
      if (stack_top in [ST_bracket, ST_index]) and not (neu in [ST_bracket, ST_index]) then error := {$ifdef usa}'Illegal structure within expression'{$else}
          {$ifdef fra}' Structure non conforme dans l'' expression'{$else}
          'Unzul‰ssige Struktur innerhalb Ausdruck'{$endif}{$endif};
      inc(stack_pos);
      strukt_stack[stack_pos] := neu;
    end;
  end;
begin
  q := 0;
  for zaehler := 0 to zeilennr - 2 do q := q + length(meditortext.Lines[zaehler]);
  q := q + ((zeilennr - 2) * 2);
  Klammern := 0;
  error := '';
  zeile := (del_strings(del_comment(zeile)));
  while (zeile > '') and (error = '') do
    begin
      Count := 1;
    if zeile[Count] in ['A'..'Z', 'a'..'z', '0'..'9'] then while (Count < length(zeile)) and (zeile[Count + 1] in ['A'..'Z', 'a'..'z', '0'..'9']) do inc(Count);
    if copy(zeile, 1,2) = ':=' then Count := 2;
    wort := klein(copy(zeile, 1,Count));
    p := q;
    q := q + Count;
    Delete(zeile, 1,Count);
    if wort = 'repeat' then push_strukt(ST_repeat);
    if wort = 'begin' then push_strukt(ST_begin);
    if wort = 'while' then push_strukt(ST_while);
    if wort = 'case' then push_strukt(ST_case);
    if wort = 'for' then push_strukt(ST_for);
    if wort = 'if' then push_strukt(ST_if);
    if wort = '(' then 
    begin 
      push_strukt(ST_bracket);
      inc(Klammern)
    end;
    if wort = '[' then 
    begin 
      push_strukt(ST_index);
      inc(Klammern)
    end;
    if wort = 'var' then push_strukt(st_var);
{{Vorsicht: THEN IF statt AND ist jeweils notwendig, da der Seiteneffekt
        von pop_strukt nur bei erf¸llter Vorbedingung aufgerufen werden darf!}
    if wort = 'end' then if not (pop_strukt in [ST_begin, ST_case_of, ST_case_else]) then error := 'end ' + {$ifdef usa}'without'{$else}'ohne'{$endif} + ' begin/case';
    if wort = 'then' then if pop_strukt = ST_if then push_strukt(ST_then)
      else error := 'then ' + {$ifdef usa}'without'{$else}'ohne'{$endif} + ' if';
    if wort = 'else' then if stack_top = ST_case_of then strukt_stack[stack_pos] := ST_case_else
      else if pop_strukt <> ST_then then error := 'else ' + {$ifdef usa}'without'{$else}'ohne'{$endif} + ' then';
    if (wort = 'to') or (wort = 'downto') then if pop_strukt = ST_for then push_strukt(ST_for_to)
      else error := 'to/downto ' + {$ifdef usa}'without'{$else}'ohne'{$endif} + ' for';
    if wort = 'do' then if not (pop_strukt in [ST_for_to, ST_while]) then error := 'do ' + {$ifdef usa}'without'{$else}'ohne'{$endif} + ' for/while';
    if wort = 'until' then if pop_strukt <> ST_repeat then error := 'until ' + {$ifdef usa}'without'{$else}'ohne'{$endif} + ' repeat';
    if (wort = 'of') and (stack_top <> st_var) then if pop_strukt = ST_case then push_strukt(ST_case_of)
      else error := 'of ' + {$ifdef usa}'without'{$else}'ohne'{$endif} + ' case';
    if wort = ')' then if pop_strukt = ST_bracket then dec(Klammern)
      else error := ') ' + {$ifdef usa}'without'{$else}'ohne'{$endif} + ' (';
    if wort = ']' then if pop_strukt = ST_index then dec(Klammern)
      else error := '] ' + {$ifdef usa}'without'{$else}'ohne'{$endif} + ' [';
    if (wort = ';') then if (klammern = 0) and (stack_top = ST_then) then dec(stack_pos)
      else if stack_top = st_var then pop_strukt;
    if (wort = ',') and (Klammern = 0) and not (stack_top = st_var) then error := {$ifdef usa}''','' out of arg-list'{$else}
        {$ifdef fra}''','' en dehors liste arguments'{$else}
        ''','' auﬂerhalb Argumentliste'{$endif}{$endif};
    if (wort = ':') and (stack_top <> st_var) then if (stack_top <> ST_case_of) then error := {$ifdef usa}''':'' out of case-list'{$else}
          {$ifdef fra}''':'' en dehors liste cas'{$else}''':'' auﬂerhalb Case-Liste'{$endif}{$endif};
    if (wort = 'allestrukturenabgearbeitet') and (stack_pos <> 0) then error := {$ifdef usa}'Program is uncomplete '{$else}
        {$ifdef fra}' Programme incomplet'{$else}
        'Programm unvollst‰ndig'{$endif}{$endif};
  end;
  if error = '' then check_strukt := True
  else 
  begin
(*			meditortext.selstart:=p;
			meditortext.sellength:=0;*)
    Display_message(error, zeilennr, zeilennr);
    check_strukt := False;
  end;
end;

function tEWindow.check(var zeile: String; zeilennr: Longint): Boolean;
var 
  error: String;
  p: Longint;
begin
  check := True;
  Error := '';
  if not Check_syntax(zeile) then Error := Error + {$ifdef usa}'Syntax Error! '{$else}
      {$ifdef fra}'Erreur de syntaxe! '{$else}'Fehler im Syntax! '{$endif}{$endif};
  if not Check_brackets(zeile) then Error := Error + {$ifdef usa}'Parenthese Error! '{$else}
      {$ifdef fra}' Erreur de parenthËses! '{$else}'Klammer nicht korrekt! '{$endif}{$endif};
  if not Check_parentheses(zeile) then Error := Error + {$ifdef usa}'String Expression incorrect! '{$else}
      {$ifdef fra}' Expression string incorrecte! '{$else}
      'Stringausdruck nicht korrekt!'{$endif}{$endif};
  if error <> '' then 
  begin
    Display_message(error, zeilennr - 1,zeilennr - 1);
    check := False;
  end;
end;

procedure Tewindow.meditortextKeyPress(Sender: TObject; var Key: Char);
var 
  curr_line, prev_line, next_line, oldline, new_prev_line: String;
  p, l, ln, altsel: Integer;
  d: Boolean;
begin
  if not meditortext.ReadOnly then case key of
      chr(vk_return): with meditortext do
        begin
          setseltextbuf(chr(13) + chr(10));
					if AutoFunktionen.autoindent or AutoFunktionen.autosyntax or AutoFunktionen.autokompr or AutoFunktionen.autoassignments or AutoFunktionen.autoinstrformat then
          begin
            ln := caretpos.y;
						if selstart > 1 then
            begin
							selstart := selstart - 2;
              Getlines(curr_line, prev_line, next_line);
							if AutoFunktionen.autokompr then curr_line := kompr(curr_line);
							if AutoFunktionen.autoassignments then curr_line := convert_assignment(curr_line);
							if AutoFunktionen.autoinstrformat then
							begin
								new_prev_line := prev_line;
								curr_line := convert_instrformat(curr_line, prev_line, next_line, ln - 1,new_prev_line);
								//            if ln>1 then meditortext.lines[ln-2]:=new_prev_line;
							end;
							if AutoFunktionen.autosyntax then d := check(curr_line, ln - 1)
							else d := True;
							if AutoFunktionen.autoindent then curr_line := indent(curr_line, prev_line);
							Writeline(curr_line, ln - 1);
							if d then selstart := selstart + 2;
							sellength := 0;
						end;
					end;
          key := chr(0);
        end;

      chr(vk_tab): with meditortext do
        begin
          setseltextbuf('  ');
          sellength := 0;
          key := chr(0);
        end;
    end;
end;

procedure Tewindow.meditortextKeyDown(Sender: TObject; var Key: Word;
  Shift: TShiftState);
var 
  curr_line, prev_line, next_line, oldline, new_prev_line: String;
  p, l, ln, altsel, altsellength: Longint;
  d: Boolean;
begin
  if not meditortext.ReadOnly then case key of
      vk_down: with meditortext do 
        begin
          //		sellength:=0;
          l := caretpos.y;
          p := caretpos.x;
					altsel := selstart;
          altsellength := sellength;
					if AutoFunktionen.autoindent or AutoFunktionen.autosyntax or AutoFunktionen.autokompr or AutoFunktionen.autoassignments or AutoFunktionen.autoinstrformat then
          begin
            Getlines(curr_line, prev_line, next_line);
            oldline := curr_line;
						if AutoFunktionen.autokompr then curr_line := kompr(curr_line);
						if AutoFunktionen.autoassignments then curr_line := convert_assignment(curr_line);
						if AutoFunktionen.autoinstrformat then
						begin
							new_prev_line := prev_line;
							curr_line := convert_instrformat(curr_line, prev_line, next_line, l, new_prev_line);
							//          if l>0 then meditortext.lines[l-1]:=new_prev_line;
						end;
						if AutoFunktionen.autosyntax then d := check(curr_line, l)
						else d := True;
						if AutoFunktionen.autoindent then curr_line := indent(curr_line, prev_line);
            if oldline <> curr_line then Writeline(curr_line, l);
          end
          else d := True;{&SB23c: neu}
(*      if ssshift in shift then
      begin
				selstart:=altsel;
      	sellength:=altsellength+length(curr_line);
      end
      else
      begin
				IF (l<lines.count-1) AND d THEN
				BEGIN
					IF p<=length(lines[l+1]) THEN selstart:=altsel+length(lines[l])+2
																	 ELSE selstart:=altsel-p+length(lines[l])+length(lines[l+1])+2;
				END;
				sellength:=0;
      end;*)
          //			key:=0;
        end;
    end;
end;

procedure Tewindow.bbefehleClick(Sender: TObject);
var 
  altwindowstate: twindowstate;
begin
  bbefehle.down := not bevelvertikal.Visible;
  altwindowstate := windowstate;
  windowstate := wsnormal;
  if bbefehle.down then
  begin
    clientwidth := clientwidth + befehlebreite;
		constraints.MinWidth := 187 + Width - ClientWidth - 8 + befehlebreite;
	end
	else
	begin
		constraints.MinWidth := 187 + Width - ClientWidth - 8;
    clientwidth := clientwidth - befehlebreite;
  end;
  formresize(self);
  bevelvertikal.Visible := bbefehle.down;
  bnormale_befehle.Visible := bbefehle.down;
  lnormale_befehle.Visible := bbefehle.down;
	cnormale_befehle.Visible := bbefehle.down and pakmaform.editor_normale_befehle;
  bevelmess_befehle.Visible := bbefehle.down;
  bmess_befehle.Visible := bbefehle.down;
  lmess_befehle.Visible := bbefehle.down;
  cmess_befehle.Visible := bbefehle.down and pakmaform.editor_mess_befehle;
  bevelvariablen.Visible := bbefehle.down;
  bvariablen.Visible := bbefehle.down;
  lvariablen.Visible := bbefehle.down;
  cvariablen.Visible := bbefehle.down and pakmaform.editor_variablen;
  windowstate := altwindowstate;
  pakmaform.editor_befehle := bbefehle.down;
end;

procedure Tewindow.FormResize(Sender: TObject);
var 
  cnormale_befehle_height: Integer;
begin
  if bbefehle.down then
  begin
    meditortext.Width := clientwidth - befehlebreite - 16;
		meditortext.Height := clientheight - 66;
		bOK.Left := clientwidth - befehlebreite - bOK.Width - bAbbruch.Width - 21;
		bAbbruch.Left := clientwidth - befehlebreite - bAbbruch.Width - 8;
		bbefehle.left := clientwidth - befehlebreite - bbefehle.Width - 8;
		bevelVertikal.left := clientwidth - befehlebreite + 2;
		bevelVertikal.Height := clientheight;

		if pakmaform.editor_variablen then
		begin
			bvariablen.glyph.LoadFromResourceName(hinstance, 'SCHLIESSEN');
			if pakmaform.editor_normale_befehle and pakmaform.editor_mess_befehle then cvariablen.Height :=
					maximum(cvariablen.itemheight * 2 + 4,minimum(cvariablen.itemheight * cvariablen.Items.Count + 4,round((clientheight - 75) * 0.25)))
			else if pakmaform.editor_normale_befehle then cvariablen.Height := maximum(cvariablen.itemheight * 2 + 4,minimum(cvariablen.itemheight * cvariablen.Items.Count + 4,round((clientheight - 75) * 0.33)))
			else if pakmaform.editor_mess_befehle then cvariablen.Height := maximum(cvariablen.itemheight * 2 + 4,trunc((clientheight - 83) * 0.5))
			else cvariablen.Height := clientheight - 80;
			cvariablen.Visible := True;
		end
		else
		begin
			bvariablen.glyph.LoadFromResourceName(hinstance, 'AUFKLAPPEN');
			cvariablen.Height := 0;
			cvariablen.Visible := False;
		end;

		if pakmaform.editor_mess_befehle then
		begin
			bmess_befehle.glyph.LoadFromResourceName(hinstance, 'SCHLIESSEN');
			if pakmaform.editor_normale_befehle and pakmaform.editor_variablen then cmess_befehle.Height :=
					maximum(cmess_befehle.itemheight * 2 + 4,minimum(cmess_befehle.itemheight * cmess_befehle.Items.Count + 4,round((clientheight - 75) * 0.25)))
			else if pakmaform.editor_normale_befehle then cmess_befehle.Height := maximum(cmess_befehle.itemheight * 2 +
					4,minimum(cmess_befehle.itemheight * cmess_befehle.Items.Count + 4,round((clientheight - 75) * 0.33)))
			else if pakmaform.editor_variablen then cmess_befehle.Height := maximum(cmess_befehle.itemheight * 2 + 4,trunc((clientheight - 82) * 0.5))
			else cmess_befehle.Height := clientheight - 80;
			cmess_befehle.Visible := True;
		end
		else
		begin
			bmess_befehle.glyph.LoadFromResourceName(hinstance, 'AUFKLAPPEN');
			cmess_befehle.Height := 0;
			cmess_befehle.Visible := False;
		end;

		if pakmaform.editor_normale_befehle then
		begin
			bnormale_befehle.glyph.LoadFromResourceName(hinstance, 'SCHLIESSEN');
			cnormale_befehle_height := clientheight - 86 - cmess_befehle.Height - cvariablen.Height + 3 * Integer(not pakmaform.editor_mess_befehle) + 3 * Integer(not pakmaform.editor_variablen);
			if pakmaform.editor_mess_befehle then
			begin
				cnormale_befehle.Height := minimum(cnormale_befehle_height, cnormale_befehle.itemheight * cnormale_befehle.Items.Count + 4);
				if cnormale_befehle_height > cnormale_befehle.Height then cmess_befehle.Height := cmess_befehle.Height + cnormale_befehle_height - cnormale_befehle.Height;
			end
			else cnormale_befehle.Height := cnormale_befehle_height;
			cnormale_befehle.Visible := True;
		end
		else
		begin
			bnormale_befehle.glyph.LoadFromResourceName(hinstance, 'AUFKLAPPEN');
			cnormale_befehle.Height := 0;
			cnormale_befehle.Visible := False;
		end;

		bnormale_befehle.left := clientwidth - befehlebreite + 13;
		lnormale_befehle.left := bnormale_befehle.left + 16;
		cnormale_befehle.left := bnormale_befehle.left;

		bevelmess_befehle.left := bnormale_befehle.left - 10;
		bevelmess_befehle.top := cnormale_befehle.top + cnormale_befehle.Height + 5 - 3 * Integer(not pakmaform.editor_normale_befehle);
		bmess_befehle.left := bnormale_befehle.left;
		bmess_befehle.top := bevelmess_befehle.top + 6;
		lmess_befehle.left := bnormale_befehle.left + 16;
		lmess_befehle.top := bmess_befehle.top;
		cmess_befehle.left := bnormale_befehle.left;
		cmess_befehle.top := bmess_befehle.top + 16;

		bevelvariablen.left := bnormale_befehle.left - 10;
		bevelvariablen.top := cmess_befehle.top + cmess_befehle.Height + 5 - 3 * Integer(not pakmaform.editor_mess_befehle);
		bvariablen.left := bnormale_befehle.left;
		bvariablen.top := bevelvariablen.top + 6;
		lvariablen.left := bnormale_befehle.left + 16;
		lvariablen.top := bvariablen.top;
		cvariablen.left := bnormale_befehle.left;
		cvariablen.top := bvariablen.top + 16;

		bnormale_befehle.Enabled := pakmaform.editor_mess_befehle or pakmaform.editor_variablen;
		bmess_befehle.Enabled := pakmaform.editor_normale_befehle or pakmaform.editor_variablen;
		bvariablen.Enabled := pakmaform.editor_normale_befehle or pakmaform.editor_mess_befehle;
	end
	else
	begin
		meditortext.Width := clientwidth - 16;
		meditortext.Height := clientheight - 66;
		bOK.Left := clientwidth - bOK.Width - bAbbruch.Width - 21;
		bAbbruch.Left := clientwidth - bAbbruch.Width - 8;
		bbefehle.left := clientwidth - bbefehle.Width - 8;
	end;
end;

procedure Tewindow.cnormale_befehleDblClick(Sender: TObject);
var
	befehl: String;
	klammerpos: Longint;
begin
	if meditortext.ReadOnly then exit;
	befehl := cnormale_befehle.items[cnormale_befehle.ItemIndex];
	klammerpos := pos('(', befehl);
	if klammerpos = 0 then klammerpos := length(befehl);
	meditortext.seltext := copy(befehl, 1,klammerpos);
	meditortext.SetFocus;
end;

procedure Tewindow.cvariablenDblClick(Sender: TObject);
var 
  variable: String;
begin
  if meditortext.ReadOnly then exit;
  variable := cvariablen.items[cvariablen.ItemIndex];
  meditortext.seltext := variable;
  meditortext.SetFocus;
end;

procedure Tewindow.cnormale_befehleKeyUp(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  if key = vk_return then cnormale_befehledblclick(self);
end;

procedure Tewindow.cvariablenKeyUp(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  if key = vk_return then cvariablendblclick(self);
end;

procedure tewindow.showfinddialog;
begin
  suchendialog.left := (pakmaform.Width - 368) div 2 + pakmaform.left;
  suchendialog.top := (pakmaform.Height - 127) div 2 + pakmaform.top;
  suchendialog.Execute;
end;

procedure Tewindow.suchendialogFind(Sender: TObject);
var
  FoundAt: LongInt;
  StartPos, ToEnd: Integer;
  searchoptions: tsearchtypes;
begin
  with meditortext do
  begin
    if SelLength <> 0 then
    begin
			StartPos := SelStart + sellength;
    end
    else
    begin
      StartPos := 0;
    end;
    ToEnd := Length(Text) - startpos;
    searchoptions := [];
    if frmatchcase in suchendialog.options then searchoptions := [stmatchcase];
    if frwholeword in suchendialog.options then searchoptions := searchoptions + [stwholeword];
    FoundAt := FindText(suchendialog.FindText, StartPos, ToEnd, searchoptions);
    if FoundAt <> -1 then
    begin
      SetFocus;
			selstart := foundat;
			SetzeScroller;
			selstart := foundat;
			SelLength := Length(suchendialog.FindText);
      update;
    end
    else messagebeep(0);
  end;
end;

procedure tewindow.findnext;
begin
  if not suchendialog_showing then showfinddialog 
  else suchendialogfind(self);
end;

procedure Tewindow.suchendialogShow(Sender: TObject);
begin
  suchendialog_showing := True;
end;

procedure Tewindow.suchendialogClose(Sender: TObject);
begin
  suchendialog_showing := False;
end;

procedure tewindow.showreplacedialog;
begin
  ersetzendialog.left := (pakmaform.Width - 368) div 2 + pakmaform.left;
  ersetzendialog.top := (pakmaform.Height - 127) div 2 + pakmaform.top;
  ersetzendialog.Execute;
end;

procedure Tewindow.ersetzendialogFind(Sender: TObject);
var
  FoundAt: LongInt;
  StartPos, ToEnd: Integer;
  searchoptions: tsearchtypes;
begin
  with meditortext do
  begin
    if SelLength <> 0 then
    begin
			StartPos := SelStart + sellength;
    end
    else
    begin
      StartPos := 0;
    end;
    ToEnd := Length(Text) - startpos;
    searchoptions := [];
    if frmatchcase in ersetzendialog.options then searchoptions := [stmatchcase];
    if frwholeword in ersetzendialog.options then searchoptions := searchoptions + [stwholeword];
    FoundAt := FindText(ersetzendialog.FindText, StartPos, ToEnd, searchoptions);
    if FoundAt <> -1 then
    begin
      SetFocus;
			selstart := foundat;
			SetzeScroller;
			selstart := foundat;
			SelLength := Length(ersetzendialog.FindText);
      update;
    end
    else messagebeep(0);
  end;
end;

procedure Tewindow.ersetzendialogReplace(Sender: TObject);
var
  FoundAt, found: LongInt;
  StartPos, ToEnd: Integer;
  searchoptions: tsearchtypes;
begin
  with meditortext do
  begin
    if (SelLength <> 0) and not (frreplaceall in ersetzendialog.options) then
    begin
			StartPos := SelStart + sellength;
    end
    else
    begin
      StartPos := 0;
    end;
    ToEnd := Length(Text) - startpos;
    searchoptions := [];
    if frmatchcase in ersetzendialog.options then searchoptions := [stmatchcase];
    if frwholeword in ersetzendialog.options then searchoptions := searchoptions + [stwholeword];
    found := 0;
    repeat
      FoundAt := FindText(ersetzendialog.FindText, StartPos, ToEnd, searchoptions);
      if FoundAt <> -1 then
      begin
        inc(found);
        SetFocus;
				selstart := foundat;
				SetzeScroller;
				selstart := foundat;
        SelLength := Length(ersetzendialog.FindText);
        seltext := ersetzendialog.ReplaceText;
        update;
      end;
			startpos := selstart + length(ersetzendialog.ReplaceText);
    until (foundat = -1) or not (frreplaceall in ersetzendialog.options);
    if found = 0 then messagebeep(0);
  end;
end;

procedure Tewindow.meditortextKeyUp(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  meditortextchange(self);
end;

procedure Tewindow.meditortextSelectionChange(Sender: TObject);
begin
  meditortextchange(self);
end;

procedure Tewindow.bnormale_befehleClick(Sender: TObject);
begin
  pakmaform.editor_normale_befehle := not pakmaform.editor_normale_befehle;
  formresize(self);
end;

procedure Tewindow.cmess_befehleDblClick(Sender: TObject);
var 
  befehl: String;
  klammerpos: Longint;
begin
  if meditortext.ReadOnly then exit;
  befehl := cmess_befehle.items[cmess_befehle.ItemIndex];
  klammerpos := pos('(', befehl);
  if klammerpos = 0 then klammerpos := length(befehl);
  meditortext.seltext := copy(befehl, 1,klammerpos);
  meditortext.SetFocus;
end;

procedure Tewindow.cmess_befehleKeyUp(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  if key = vk_return then cmess_befehledblclick(self);
end;

procedure Tewindow.bmess_befehleClick(Sender: TObject);
begin
  pakmaform.editor_mess_befehle := not pakmaform.editor_mess_befehle;
  formresize(self);
end;

procedure Tewindow.bvariablenClick(Sender: TObject);
begin
  pakmaform.editor_variablen := not pakmaform.editor_variablen;
  formresize(self);
end;

procedure autocreate_schieber;
var
	liste, variablen: TStringList;
	zaehler, fensterzaehler, elementzaehler, ergebnis, links, elementanzahl, variablenzaehler: Longint;
	schieberpos: Byte;
	zeile, variable, fehlende_schieber, schiebername: String;
	exists: Boolean;
	schieber: pschieber;
	startpunkt, endpunkt: tpoint;
begin
	if not FileExists(kernprogramm_editorfile) then exit;
	variablen := TStringList.Create;
	Liste := MergeCoreLists;
	fehlende_schieber := '';
	for zaehler := 0 to liste.Count - 1 do
	begin
		zeile := del_comment(liste[zaehler]);
		schieberpos := pos('SCHIEBER', uppercase(del_comment(zeile)));
		if (schieberpos <> 0) and ((schieberpos = 1) or (zeile[schieberpos - 1] in [' ', '='])) then
		begin
			schieberpos := schieberpos + pos('(', copy(zeile, schieberpos, length(zeile) - schieberpos + 1));
			variable := klein(trim(copy(zeile, schieberpos, pos(')', copy(zeile, schieberpos, length(zeile) - schieberpos + 1)) - 1)));
			exists := False;
			for fensterzaehler := 0 to pakmaform.ausgaben.Count - 1 do for elementzaehler := 0 to tgedit(pakmaform.ausgaben.items[fensterzaehler]).liste.Count - 1 do
					if (pelement(tgedit(pakmaform.ausgaben.items[fensterzaehler]).liste.items[elementzaehler]).typ = ed_schieber) and
						(klein(pschieber(tgedit(pakmaform.ausgaben.items[fensterzaehler]).liste.items[elementzaehler]).eigen.varname) = variable) then exists := True;
			if not exists then
			begin
				exists := False;
				for variablenzaehler := 0 to variablen.Count - 1 do if variablen.Strings[variablenzaehler] = variable then exists := True;
				if not exists then
				begin
					fehlende_schieber := fehlende_schieber + variable + ', ';
					variablen.add(variable);
				end;
			end;
		end;
	end;
	if variablen.Count <> 0 then
	begin
		fehlende_schieber := copy(fehlende_schieber, 1,length(fehlende_schieber) - 2);
		ergebnis := messagedlg('F¸r folgende Variablen waren keine Schieber definiert: ' + fehlende_schieber + '. Bitte die Eigenschaften der neu erstellten Schieber ¸berpr¸fen!',
			mtInformation, [mbOK, mbCancel], 0);
	end
	else ergebnis := mrCancel;
	if ergebnis <> mrCancel then
	begin
		startpunkt := point(3,3);
		endpunkt := point(153,60);
		for zaehler := 0 to variablen.Count - 1 do
		begin
			exists := False;
			for fensterzaehler := 0 to pakmaform.ausgaben.Count - 1 do for elementzaehler := 0 to tgedit(pakmaform.ausgaben.items[fensterzaehler]).liste.Count - 1 do
					if (pelement(tgedit(pakmaform.ausgaben.items[fensterzaehler]).liste.items[elementzaehler]).Name = 'Schieber_' + variablen[zaehler]) then exists := True;
			if exists then
			begin
				elementanzahl := 1;
				repeat
					inc(elementanzahl);
					exists := False;
					for fensterzaehler := 0 to pakmaform.ausgaben.Count - 1 do for elementzaehler := 0 to tgedit(pakmaform.ausgaben.items[fensterzaehler]).liste.Count - 1 do
							if (pelement(tgedit(pakmaform.ausgaben.items[fensterzaehler]).liste.items[elementzaehler]).Name = 'Schieber_' + variablen[zaehler] + ' ' + stri(elementanzahl)) then exists := True;
				until not exists;
				schiebername := 'Schieber_' + variablen[zaehler] + ' ' + stri(elementanzahl);
			end
			else schiebername := 'Schieber_' + variablen[zaehler];

			for fensterzaehler := 0 to pakmaform.ausgaben.Count - 1 do
			begin
				schieber := new(pschieber, init(startpunkt, endpunkt, clblack, clwhite, False, id_schieber, tgedit(pakmaform.ausgaben.items[fensterzaehler]), True));
				strpcopy(schieber.eigen.varname, variablen[zaehler]);
				schieber.Name := schiebername;
				tgedit(pakmaform.ausgaben.items[fensterzaehler]).liste.insert(schieber);
				schieber.S_Schieber.Visible := True;
			end;
			startpunkt.x := startpunkt.x + 160;
			endpunkt.x := endpunkt.x + 160;
		end;
		for fensterzaehler := 0 to pakmaform.ausgaben.Count - 1 do tgedit(pakmaform.ausgaben.items[fensterzaehler]).redraw(True);
	end;
	variablen.Free;
	liste.Free;
end;

procedure Tewindow.bOKClick(Sender: TObject);
begin
	ModalResult := mrOK;
	close;
end;

procedure Tewindow.bAbbruchClick(Sender: TObject);
begin
	close;
end;

procedure Tewindow.SetzeScroller;
begin
	if meditorText.CaretPos.y > 0 then
	begin
		sendMessage(meditortext.handle, WM_KEYDOWN, VK_UP, 1);
		sendMessage(meditortext.handle, WM_KEYUP, VK_UP, 1);
	end
	else if meditorText.CaretPos.y < meditorText.Lines.Count then
	begin
		sendMessage(meditortext.handle, WM_KEYDOWN, VK_DOWN, 1);
		sendMessage(meditortext.handle, WM_KEYUP, VK_DOWN, 1);
	end
end;

end.
