unit fpakeditErweiterung;

interface

uses
	Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
	StdCtrls, pakconst, pakglob, pakobj, msutils, elemente, ExtCtrls, Buttons,
	ComCtrls, fpakedit;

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

	TeXwindow = class(TForm)
		bbefehle: TSpeedButton;
		BevelVertikal: TBevel;
		cnormale_befehle: TListBox;
		lnormale_befehle: TLabel;
		lvariablen: TLabel;
		cvariablen: TListBox;
		bevelvariablen: TBevel;
		suchendialog: TFindDialog;
		ersetzendialog: TReplaceDialog;
		bnormale_befehle: TSpeedButton;
		bvariablen: TSpeedButton;
		bevelmess_befehle: TBevel;
		lmess_befehle: TLabel;
		cmess_befehle: TListBox;
		bmess_befehle: TSpeedButton;
		bOK: TButton;
		bAbbruch: TButton;
		pcEditorText: TPageControl;
    tsInit: TTabSheet;
    mInitText: TRichEdit;
    tsAusgabe: TTabSheet;
    mAusgabeText: TRichEdit;
		procedure FormCreate(Sender: TObject);
		procedure FormActivate(Sender: TObject);
		procedure FormDeactivate(Sender: TObject);
		procedure FormClose(Sender: TObject; var Action: TCloseAction);
		procedure FormCloseQuery(Sender: TObject; var CanClose: Boolean);
		procedure mInitTextChange(Sender: TObject);
		procedure mInitTextKeyPress(Sender: TObject; var Key: Char);
		procedure mInitTextKeyDown(Sender: TObject; var Key: Word;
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
		procedure mInitTextKeyUp(Sender: TObject; var Key: Word;
			Shift: TShiftState);
		procedure mInitTextSelectionChange(Sender: TObject);
		procedure bnormale_befehleClick(Sender: TObject);
		procedure cmess_befehleDblClick(Sender: TObject);
		procedure cmess_befehleKeyUp(Sender: TObject; var Key: Word;
			Shift: TShiftState);
		procedure bmess_befehleClick(Sender: TObject);
		procedure bvariablenClick(Sender: TObject);
		procedure bOKClick(Sender: TObject);
		procedure bAbbruchClick(Sender: TObject);
		procedure mAusgabeTextChange(Sender: TObject);
		procedure mAusgabeTextKeyDown(Sender: TObject; var Key: Word;
			Shift: TShiftState);
		procedure mAusgabeTextKeyPress(Sender: TObject; var Key: Char);
		procedure mAusgabeTextKeyUp(Sender: TObject; var Key: Word;
			Shift: TShiftState);
		procedure mAusgabeTextSelectionChange(Sender: TObject);
    procedure pcEditorTextChange(Sender: TObject);
	private
		suchendialog_showing: Boolean;
		procedure SetzeScroller;
		procedure TextChange(Text: TRichEdit);
		procedure TextKeyDown(Text: TRichEdit; var Key: Word;
			Shift: TShiftState);
		procedure TextKeyPress(Text: TRichEdit; var Key: Char);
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

 //var	ewindow: Tewindow;

implementation

uses pakmain, paksave, fpakrang, fpakvars, fdebug, clipbrd, fpakout;

{$R *.DFM}

procedure TeXwindow.FormCreate(Sender: TObject);
var
	aut: String[100];{&CK27:wird wieder gebraucht}
	p, err: Integer;{&CK27:p hinzugefgt}
	_str: array[0..255] of Char;
	Source: textfile;{&CK27:neue Variable}
	col: tcolors;
begin
	Datei_Kopieren(kernprogramm_erweiterung_editorfile_Init, TD + '\editorXI.alt');
	Datei_Kopieren(kernprogramm_erweiterung_editorfile_Ausgabe, TD + '\editorXA.alt');
	left := editorX_rect.left;
	top := editorX_rect.top;
	suchendialog_showing := False;
	Width := editorX_rect.Width;
	Height := editorX_rect.Height;
	formresize(self);
	if pakmaform.entwicklungsmodus and compiler_vorhanden then Caption := 'Erweiterung (editierbar)'
	else Caption := 'Erweiterung (nicht editierbar)';
	mInittext.ReadOnly := not pakmaform.entwicklungsmodus or not compiler_vorhanden;
	mAusgabetext.ReadOnly := not pakmaform.entwicklungsmodus or not compiler_vorhanden;
	if pakmaform.editor_befehle then
  begin
		bbefehle.down := True;
		bbefehleclick(self);
	end;
	formresize(self);
end;

procedure TeXwindow.FormActivate(Sender: TObject);
var Source: TextFile;
		aut: String;
		p: Integer;
begin
	pakmaform.topausgabe := -1;
	if pakmaform.entwicklungsmodus and compiler_vorhanden then compiliert := id_nicht_compiliert;{&SB13: neu}
	aendere_hauptmenue(id_menue_editor);{&SB9: ersetzt obige ausgeklammerte Anweisung}
	pcEditorText.ActivePageIndex := Integer(editorX_ActivePage);
	pcEditorTextChange(Self);
	if pcEditorText.ActivePage = tsInit then mInitText.SetFocus else mAusgabeText.SetFocus;
	if fileexists(kernprogramm_erweiterung_editorfile_Init) then mInittext.Lines.loadfromfile(kernprogramm_erweiterung_editorfile_Init);
	if fileexists(kernprogramm_erweiterung_editorfile_Ausgabe) then mAusgabetext.Lines.loadfromfile(kernprogramm_erweiterung_editorfile_Ausgabe);
	mInittext.selstart := pakmaform.editorX_cursorpos_Init;
	mAusgabetext.selstart := pakmaform.editorX_cursorpos_Ausgabe;
	SetzeScroller;
	mInittext.selstart := pakmaform.editorX_cursorpos_Init;
	mAusgabetext.selstart := pakmaform.editorX_cursorpos_Ausgabe;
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

procedure TeXwindow.FormDeactivate(Sender: TObject);
begin
	if ModalResult = mrIgnore then exit;
	if not mInittext.ReadOnly then glob_changed := True;
	if pakmaform.entwicklungsmodus and compiler_vorhanden then
	begin
		mInittext.Lines.savetofile(kernprogramm_erweiterung_editorfile_Init);
		mAusgabetext.Lines.savetofile(kernprogramm_erweiterung_editorfile_Ausgabe);
		create_wrk(nil, '');
	end;
	if pakmaform.entwicklungsmodus then autocreate_schieber;
	pakmaform.editorX_cursorpos_Init := mInittext.selstart;
	pakmaform.editorX_cursorpos_Ausgabe := mAusgabetext.selstart;
	editorX_ActivePage := pcEditorText.ActivePageIndex;
end;

procedure TeXwindow.FormClose(Sender: TObject; var Action: TCloseAction);
begin
	if windowstate = wsnormal then
	begin
		if bbefehle.down then
		begin
			bbefehle.down := False;
			bbefehleclick(self);
			pakmaform.editor_befehle := True;
		end;
		editorX_rect.left := left;
		editorX_rect.top := top;
		editorX_rect.Width := Width;
		editorX_rect.Height := Height;
	end;
	aendere_hauptmenue(id_menue_standard);
	action := cafree;
	pakmaform.eXwindow := NIL;
	if hkern <> 0 then
	begin
		pakmaform.SetFocus;
		if tabschieber[1].PtrSchieber <> NIL then if pschieber(tabschieber[1].ptrschieber).s_schieber.visible then pschieber(tabschieber[1].ptrschieber).S_Schieber.SetFocus;
	end;
end;

procedure teXwindow.Check_Msgfile;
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

		datei_loeschen(editor_msgfile);{&SB117: geändert}

		val(COPY(line, 3,3), z, err);
		if line[2] = 'I' then z := z + 1000;
		if err = 0 then display_message(COPY(line, 7,length(line)), z - 1,z - 1);
	end;
end;

procedure TeXwindow.FormCloseQuery(Sender: TObject; var CanClose: Boolean);
begin
	if ModalResult = mrOK then FormDeactivate(Self)
	else
	begin
		if pakmaform.entwicklungsmodus and compiler_vorhanden then
		begin
			Datei_Kopieren(TD + '\editorXI.alt', kernprogramm_erweiterung_editorfile_Init);
			if fileexists(kernprogramm_erweiterung_editorfile_Init) then mInittext.Lines.loadfromfile(kernprogramm_erweiterung_editorfile_Init);
			Datei_Kopieren(TD + '\editorXA.alt', kernprogramm_erweiterung_editorfile_Ausgabe);
			if fileexists(kernprogramm_erweiterung_editorfile_Ausgabe) then mInittext.Lines.loadfromfile(kernprogramm_erweiterung_editorfile_Ausgabe);
			create_wrk(@AutoFunktionen, '');
		end;
		if pakmaform.entwicklungsmodus then autocreate_schieber;
	end;
	CanClose := True;
	ModalResult := mrIgnore;
	Datei_Loeschen(TD + '\editorXI.alt');
	Datei_Loeschen(TD + '\editorXA.alt');
end;

procedure teXwindow.Display_Message(message: String; pos_s, pos_e: Integer);
	procedure Display(Text: TRichEdit; pos: Integer);
	var zaehler, anfangszeichen: Longint;
	begin
		Text.SetFocus;
		anfangszeichen := 0;
		for zaehler := 0 to pos - 1 do anfangszeichen := anfangszeichen + length(Text.Lines[zaehler]);
		anfangszeichen := anfangszeichen + ((pos) * 2);
		Text.selstart := anfangszeichen;
		SetzeScroller;
		Text.selstart := anfangszeichen;
		Text.SelLength := length(Text.Lines[pos]);
	end;
begin
	if pos_s >= 1000 then
	begin
		pcEditorText.ActivePage := tsInit;
		Display(mInitText, pos_s - 1000);
	end
	else
	begin
		pcEditorText.ActivePage := tsAusgabe;
		Display(mAusgabeText, pos_s);
	end;
	if trim(message) <> '' then
	begin
		messageBeep(0);
		messagedlg(message, mtInformation, [mbOK], 0);
	end;
end;

procedure TeXWindow.TextChange(Text: TRichEdit);
begin
	pakmaform.mAusschneiden1.Enabled := Text.SelLength > 0;
	pakmaform.mKopieren1.Enabled := Text.SelLength > 0;
	pakmaform.mEinfuegen1.Enabled := Clipboard.HasFormat(CF_Text);
	pakmaform.mAllesAuswaehlen.Enabled := Text.Lines.Count > 0;
	pakmaform.mSuchen.Enabled := Text.Lines.Count > 0;
	pakmaform.mLoeschen.Enabled := Text.SelLength > 0;
	pakmaform.mAllesloeschen.Enabled := Text.Lines.Count > 0;
	pakmaform.updatemenuitems(self);
end;

procedure TeXwindow.mInitTextChange(Sender: TObject);
begin
	TextChange(MInitText);
end;

procedure teXwindow.Getlines(var curr_line, prev_line, next_line: String);
var Text: TRichEdit;
begin
	if pcEditorText.ActivePage = tsInit then Text := mInitText else Text := mAusgabeText;
	with Text do
	begin
		curr_line := Lines[caretpos.y];
		if caretpos.y < Lines.Count - 1 then next_line := Lines[caretpos.y + 1]
		else next_line := '';
		if caretpos.y > 0 then prev_line := Lines[caretpos.y - 1]
		else prev_line := '';
	end;
end;

procedure teXwindow.writeline(line: String; linenr: Longint);
begin
	if pcEditorText.ActivePage = tsInit then mInitText.Lines[linenr] := line else mAusgabeText.Lines[linenr] := line;
end;

function teXwindow.Indent(curr_line, prev_line: String): String;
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
    if (extrakt[3] = ' or'){&CK34:ge„nderter Vergleichsstring} or (extrakt[3] = ')or') or (extrakt[4] = ' and') or (extrakt[4] = ')and') or (extrakt[4] = ' mod') or
      (extrakt[4] = ')mod') or (extrakt[4] = ' div') or (extrakt[4] = ')div') or (prev_line[l] in ['+', '-', '*', '/', '>', '<', '=']) then ind := ind + 7;
    for i := 3 to 4 do extrakt[i] := klein(copy(c_line, 1,i));{&CK34:neue Zeile}
    if (extrakt[3] = 'or '){&CK34:ge„nderter Vergleichsstring} or (extrakt[3] = 'or(') or (extrakt[4] = 'and ') or (extrakt[4] = 'and(') or (extrakt[4] = 'mod ') or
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

function teXwindow.Check_brackets(line: String): Boolean;
var 
  c, cp, ep: Integer;{&CK38a:ep}
begin
{&CK4a: die Zeile unterbindet die Strukturüberprüfung von Klammern, die in
  Kommentaren/Strings stehen}
  line := del_strings(del_comment(line));
  cp := 0;
  ep := 0;{&CK38b:ep}
  for c := 1 to length(line) do case line[c] of
      '(': INC(cp);
      {&CK4b: Else-Teil bewirkt, daß die Konstruktion )( als unzulässig erkannt wird}
      ')': if cp > 0 then DEC(cp)
        else cp := 1000;
      '[': INC(ep);{&CK38c:neu}
      ']': if ep > 0 then DEC(ep)
        else ep := 1000;{&CK38d:neu}
    end;
  {&CK4c: Korrektur bewirkt, daß auch 2 Klammern zuviel als Fehler zählen}
  Check_brackets := (cp = 0) and (ep = 0);{&CK38e:ep}
end;

function teXwindow.check_parentheses(line: String): Boolean;
var 
  c, cp: Integer;
begin
  {&CK5: die Zeile unterbindet die String-Überprüfung innerhalb von Kommentaren}
  line := del_comment(line);
  cp := 0;
  for c := 1 to length(line) do if line[c] = #39 then INC(cp);
  check_parentheses := cp mod 2 = 0;
end;

function teXwindow.check_syntax(zeile: String): Boolean;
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
{&CK2: Zwei unübersichtliche WHILE-Zeilen sind weggefallen, da dieselben
    Operationen von der 'trim'-Funktion in der anschließenden Zeile
    erledigt werden können}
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

function teXwindow.check_strukt(zeile: String; zeilennr: Longint): Boolean;
var 
	Text: TRichEdit;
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
					'Unzulässige Struktur innerhalb Ausdruck'{$endif}{$endif};
			inc(stack_pos);
			strukt_stack[stack_pos] := neu;
		end;
	end;
begin
	if pcEditorText.ActivePage = tsInit then Text := mInitText else Text := mAusgabeText;
	q := 0;
	for zaehler := 0 to zeilennr - 2 do q := q + length(Text.Lines[zaehler]);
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
				von pop_strukt nur bei erfüllter Vorbedingung aufgerufen werden darf!}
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
				''','' außerhalb Argumentliste'{$endif}{$endif};
		if (wort = ':') and (stack_top <> st_var) then if (stack_top <> ST_case_of) then error := {$ifdef usa}''':'' out of case-list'{$else}
					{$ifdef fra}''':'' en dehors liste cas'{$else}''':'' außerhalb Case-Liste'{$endif}{$endif};
		if (wort = 'allestrukturenabgearbeitet') and (stack_pos <> 0) then error := {$ifdef usa}'Program is uncomplete '{$else}
				{$ifdef fra}' Programme incomplet'{$else}
				'Programm unvollständig'{$endif}{$endif};
	end;
	if error = '' then check_strukt := True
	else
	begin
(*			Text.selstart:=p;
			Text.sellength:=0;*)
		Display_message(error, zeilennr, zeilennr);
		check_strukt := False;
	end;
end;

function teXwindow.check(var zeile: String; zeilennr: Longint): Boolean;
var 
  error: String;
	p: Longint;
begin
  check := True;
  Error := '';
  if not Check_syntax(zeile) then Error := Error + {$ifdef usa}'Syntax Error! '{$else}
      {$ifdef fra}'Erreur de syntaxe! '{$else}'Fehler im Syntax! '{$endif}{$endif};
	if not Check_brackets(zeile) then Error := Error + {$ifdef usa}'Parenthese Error! '{$else}
      {$ifdef fra}' Erreur de parenthèses! '{$else}'Klammer nicht korrekt! '{$endif}{$endif};
  if not Check_parentheses(zeile) then Error := Error + {$ifdef usa}'String Expression incorrect! '{$else}
      {$ifdef fra}' Expression string incorrecte! '{$else}
			'Stringausdruck nicht korrekt!'{$endif}{$endif};
  if error <> '' then 
  begin
    Display_message(error, zeilennr - 1,zeilennr - 1);
    check := False;
	end;
end;

procedure TeXwindow.TextKeyPress(Text: TRichEdit; var Key: Char);
var
	curr_line, prev_line, next_line, oldline, new_prev_line: String;
	p, l, ln, altsel: Integer;
	d: Boolean;
begin
	if not Text.ReadOnly then case key of
			chr(vk_return): with Text do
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
								//            if ln>1 then Text.lines[ln-2]:=new_prev_line;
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

			chr(vk_tab): with Text do
				begin
					setseltextbuf('  ');
					sellength := 0;
					key := chr(0);
				end;
		end;
end;

procedure TeXwindow.mInitTextKeyPress(Sender: TObject; var Key: Char);
begin
	TextKeyPress(mInitText, Key);
end;

procedure TeXwindow.TextKeyDown(Text: TRichEdit; var Key: Word;
	Shift: TShiftState);
var
	curr_line, prev_line, next_line, oldline, new_prev_line: String;
	p, l, ln, altsel, altsellength: Longint;
	d: Boolean;
begin
	if not Text.ReadOnly then case key of
			vk_down: with Text do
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
							//          if l>0 then Text.lines[l-1]:=new_prev_line;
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

procedure TeXwindow.mInitTextKeyDown(Sender: TObject; var Key: Word;
	Shift: TShiftState);
begin
	TextKeyDown(mInitText, Key, Shift);
end;

procedure TeXwindow.bbefehleClick(Sender: TObject);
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

procedure TeXwindow.FormResize(Sender: TObject);
var
	cnormale_befehle_height: Integer;
begin
	if bbefehle.down then
	begin
		pcEditorText.Width := clientwidth - befehlebreite - 16;
		pcEditorText.Height := clientheight - 66;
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
		pcEditorText.Width := clientwidth - 16;
		pcEditorText.Height := clientheight - 66;
		bOK.Left := clientwidth - bOK.Width - bAbbruch.Width - 21;
		bAbbruch.Left := clientwidth - bAbbruch.Width - 8;
		bbefehle.left := clientwidth - bbefehle.Width - 8;
	end;
end;

procedure TeXwindow.cnormale_befehleDblClick(Sender: TObject);
var
	befehl: String;
	klammerpos: Longint;
begin
	if mInittext.ReadOnly then exit;
	befehl := cnormale_befehle.items[cnormale_befehle.ItemIndex];
	klammerpos := pos('(', befehl);
	if klammerpos = 0 then klammerpos := length(befehl);
	if pcEditorText.ActivePage = tsInit then
	begin
		mInittext.seltext := copy(befehl, 1,klammerpos);
		mInittext.SetFocus;
	end
	else
	begin
		mAusgabetext.seltext := copy(befehl, 1,klammerpos);
		mAusgabetext.SetFocus;
	end;
end;

procedure TeXwindow.cvariablenDblClick(Sender: TObject);
var 
  variable: String;
begin
	if mInittext.ReadOnly then exit;
  variable := cvariablen.items[cvariablen.ItemIndex];
	if pcEditorText.ActivePage = tsInit then
	begin
		mInittext.seltext := variable;
		mInittext.SetFocus;
	end
	else
	begin
		mAusgabetext.seltext := variable;
		mAusgabetext.SetFocus;
	end;
end;

procedure TeXwindow.cnormale_befehleKeyUp(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  if key = vk_return then cnormale_befehledblclick(self);
end;

procedure TeXwindow.cvariablenKeyUp(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  if key = vk_return then cvariablendblclick(self);
end;

procedure teXwindow.showfinddialog;
begin
	suchendialog.left := (pakmaform.Width - 368) div 2 + pakmaform.left;
  suchendialog.top := (pakmaform.Height - 127) div 2 + pakmaform.top;
  suchendialog.Execute;
end;

procedure TeXwindow.suchendialogFind(Sender: TObject);
var
	Text: TRichEdit;
	FoundAt: LongInt;
	StartPos, ToEnd: Integer;
	searchoptions: tsearchtypes;
begin
	if pcEditorText.ActivePage = tsInit then Text := mInitText else Text := mAusgabeText;
	with Text do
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

procedure teXwindow.findnext;
begin
  if not suchendialog_showing then showfinddialog 
  else suchendialogfind(self);
end;

procedure TeXwindow.suchendialogShow(Sender: TObject);
begin
  suchendialog_showing := True;
end;

procedure TeXwindow.suchendialogClose(Sender: TObject);
begin
  suchendialog_showing := False;
end;

procedure teXwindow.showreplacedialog;
begin
  ersetzendialog.left := (pakmaform.Width - 368) div 2 + pakmaform.left;
  ersetzendialog.top := (pakmaform.Height - 127) div 2 + pakmaform.top;
  ersetzendialog.Execute;
end;

procedure TeXwindow.ersetzendialogFind(Sender: TObject);
var
	Text: TRichEdit;
	FoundAt: LongInt;
	StartPos, ToEnd: Integer;
	searchoptions: tsearchtypes;
begin
	if pcEditorText.ActivePage = tsInit then Text := mInitText else Text := mAusgabeText;
	with Text do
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

procedure TeXwindow.ersetzendialogReplace(Sender: TObject);
var
	Text: TRichEdit;
	FoundAt, found: LongInt;
	StartPos, ToEnd: Integer;
	searchoptions: tsearchtypes;
begin
	if pcEditorText.ActivePage = tsInit then Text := mInitText else Text := mAusgabeText;
	with Text do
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

procedure TeXwindow.mInitTextKeyUp(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
	minittextchange(self);
end;

procedure TeXwindow.mInitTextSelectionChange(Sender: TObject);
begin
  minittextchange(self);
end;

procedure TeXwindow.bnormale_befehleClick(Sender: TObject);
begin
  pakmaform.editor_normale_befehle := not pakmaform.editor_normale_befehle;
  formresize(self);
end;

procedure TeXwindow.cmess_befehleDblClick(Sender: TObject);
var 
  befehl: String;
  klammerpos: Longint;
begin
	if mInittext.ReadOnly then exit;
	befehl := cmess_befehle.items[cmess_befehle.ItemIndex];
	klammerpos := pos('(', befehl);
	if klammerpos = 0 then klammerpos := length(befehl);
	if pcEditorText.ActivePage = tsInit then
	begin
		mInittext.seltext := copy(befehl, 1,klammerpos);
		mInittext.SetFocus;
	end
	else
	begin
		mAusgabetext.seltext := copy(befehl, 1,klammerpos);
		mAusgabetext.SetFocus;
	end;
end;

procedure TeXwindow.cmess_befehleKeyUp(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  if key = vk_return then cmess_befehledblclick(self);
end;

procedure TeXwindow.bmess_befehleClick(Sender: TObject);
begin
  pakmaform.editor_mess_befehle := not pakmaform.editor_mess_befehle;
  formresize(self);
end;

procedure TeXwindow.bvariablenClick(Sender: TObject);
begin
  pakmaform.editor_variablen := not pakmaform.editor_variablen;
  formresize(self);
end;

procedure TeXwindow.bOKClick(Sender: TObject);
begin
	ModalResult := mrOK;
	close;
end;

procedure TeXwindow.bAbbruchClick(Sender: TObject);
begin
	close;
end;

procedure TeXwindow.SetzeScroller;
	procedure Scrolle(Text: TRichEdit);
	begin
		if Text.CaretPos.y > 0 then
		begin
			sendMessage(Text.handle, WM_KEYDOWN, VK_UP, 1);
			sendMessage(Text.handle, WM_KEYUP, VK_UP, 1);
		end
		else if Text.CaretPos.y < Text.Lines.Count then
		begin
			sendMessage(Text.handle, WM_KEYDOWN, VK_DOWN, 1);
			sendMessage(Text.handle, WM_KEYUP, VK_DOWN, 1);
		end
	end;
begin
	Scrolle(mInitText);
	Scrolle(mAusgabeText);
end;

procedure TeXwindow.mAusgabeTextChange(Sender: TObject);
begin
	TextChange(mAusgabeText);
end;

procedure TeXwindow.mAusgabeTextKeyDown(Sender: TObject; var Key: Word;
	Shift: TShiftState);
begin
	TextKeyDown(mAusgabeText, Key, Shift);
end;

procedure TeXwindow.mAusgabeTextKeyPress(Sender: TObject; var Key: Char);
begin
	TextKeyPress(mAusgabeText, Key);
end;

procedure TeXwindow.mAusgabeTextKeyUp(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  mausgabetextchange(self);
end;

procedure TeXwindow.mAusgabeTextSelectionChange(Sender: TObject);
begin
	mausgabetextchange(self);
end;

procedure TeXwindow.pcEditorTextChange(Sender: TObject);
begin
	if pcEditorText.ActivePage = tsInit then mInitTextChange(Self) else mAusgabeTextChange(Self);
end;

end.
