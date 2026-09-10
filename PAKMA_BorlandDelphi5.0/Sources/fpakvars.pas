unit fpakvars;

interface

uses
	Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
	StdCtrls, Buttons, Grids, PakConst, PakGlob, msutils, elemente;

const

	max = variable_maxanzahl;{&SB92: geändert}

	entry = 40;

	max_anz_reihen = max;{&SB92: neu}

type
  Tvarwindow = class(TForm)
		sgvars: TStringGrid;
    bneu: TSpeedButton;
    bvorgabe: TSpeedButton;
    bletzterwert: TSpeedButton;
    bOK: TButton;
    bAbbruch: TButton;
    procedure FormCreate(Sender: TObject);
    procedure FormClose(Sender: TObject; var Action: TCloseAction);
    procedure bokClick(Sender: TObject);
    procedure FormActivate(Sender: TObject);
    procedure FormDeactivate(Sender: TObject);
    procedure bneuClick(Sender: TObject);
		procedure bletzterwertClick(Sender: TObject);
    procedure bvorgabeClick(Sender: TObject);
    procedure FormCloseQuery(Sender: TObject; var CanClose: Boolean);
    procedure FormResize(Sender: TObject);
    procedure bAbbruchClick(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    anz_reihen, minpos, curr_max: Integer;
(*                 PROCEDURE do_take_last(VAR Msg: TMessage); virtual id_first+id_take_last;
								 PROCEDURE do_take_predef(VAR Msg: TMessage); virtual id_first+id_take_predef;

								 procedure neu_startwert(var msg:tmessage); virtual id_first+id_neu_startwert; {&SB92: neu}

		 PROCEDURE Fatalerror(s: shortstring);

		 FUNCTION Check_extension(fname: PChar; ext: shortstring): PChar;*)
		procedure Display_Message(message: shortstring);
		function Check_Msgfile: Integer;{&CK-:jetzt Funktion}
		procedure read_datfile;
		procedure write_datfile;
		function TryClose: Boolean;
(*	         FUNCTION CanClose: boolean; virtual;
                 PROCEDURE WMDestroy(Var Msg : TMessage); virtual wm_first + wm_destroy;
                 PROCEDURE WMMDIActivate(Var msg : TMessage); virtual wm_first +wm_mdiactivate;*)

    { Public-Deklarationen }
  end;

	//var varwindow: Tvarwindow;

implementation

uses fpakout, pakmain, fpakrang, paksave;

{$R *.DFM}

procedure Tvarwindow.FormCreate(Sender: TObject);
begin
	Datei_Kopieren(var_datfile, TD + '\start.alt');
	left := startf_rect.left;
	top := startf_rect.top;
	Width := startf_rect.Width;
	Height := startf_rect.Height;
	sgVars.Width := ClientWidth - 16;
	sgVars.Height := ClientHeight - 43;
	sgvars.colwidths[0] := 100;
	sgvars.colwidths[2] := 70;
	sgvars.colwidths[3] := 70;
	sgvars.colwidths[4] := 70;
	sgvars.colwidths[1] := sgVars.ClientWidth - sgVars.ColWidths[0] - sgVars.ColWidths[2] - sgVars.ColWidths[3] - sgVars.ColWidths[4] + 11;
	sgvars.cells[0,0] := 'Variable';
	sgvars.cells[1,0] := 'Bezeichnung';
	sgvars.cells[2,0] := 'Vorgabe';
	sgvars.cells[3,0] := 'Letzter W.';
	sgvars.cells[4,0] := 'Neuer W.';
	curr_max := 0;
	if pakmaform.entwicklungsmodus and compiler_vorhanden then
	begin
		compiliert := id_nicht_compiliert;
		bneu.Enabled := True;
		bvorgabe.Enabled := True;
		bletzterwert.Enabled := True;
		sgvars.fixedcols := 0;
		sgvars.options := [goFixedVertLine, goFixedHorzLine, goVertLine, goHorzLine, goEditing, goTabs, goAlwaysShowEditor, goThumbTracking];
		sgvars.color := clwindow;
		Caption := 'Startwerte (editierbar)';
	end
	else if checkstartwerte then
	begin
		bneu.Enabled := False;
		bvorgabe.Enabled := False;
		bletzterwert.Enabled := False;
		sgvars.fixedcols := 4;
		sgvars.options := [goFixedVertLine, goFixedHorzLine, goVertLine, goHorzLine, goEditing, goTabs, goAlwaysShowEditor, goThumbTracking];
		sgvars.color := clwindow;
		Caption := 'Startwerte (nur Zahlen editierbar)';
	end
	else
	begin
		bneu.Enabled := False;
		bvorgabe.Enabled := False;
		bletzterwert.Enabled := False;
		sgvars.fixedcols := 0;
		sgvars.options := [goFixedVertLine, goFixedHorzLine, goVertLine, goHorzLine, goTabs, goThumbTracking];
		sgvars.color := clinactivecaptiontext;
		Caption := 'Startwerte (nicht editierbar)';
	end;
end;

procedure Tvarwindow.FormClose(Sender: TObject; var Action: TCloseAction);
var
	alt_aendern_gr: Boolean;
	pz: Longint;
	procedure neu_zeichnen(fenster: tgedit);
	begin
		fenster.neu_zeichnen;
		fenster.neu_zeichnen;
  end;
begin
	startf_rect.left := left;
	startf_rect.top := top;
	startf_rect.Width := Width;
	startf_rect.Height := Height;

(*  if aendern_gr then
	begin
		alt_aendern_gr:=aendern_gr; {&SB58a: neu}
		aendern_gr:=true;

		for pz:=0 to pakmaform.ausgaben^.count-1 do neu_zeichnen(pakmaform.ausgaben^.items[pz]);
		if not pakmaform.global_zwischenspeichern then
			for pz:=0 to pakmaform.ausgaben^.count-1 do neu_zeichnen(pakmaform.ausgaben^.items[pz]);
		aendern_gr:=alt_aendern_gr; {&SB58a: neu}
  end;*)

  aendere_hauptmenue(id_menue_standard);
  action := cafree;
  pakmaform.varwindow := NIL;
	if (goediting in sgvars.options) and (hkern <> 0) then
  begin
		pakmaform.SetFocus;
		if tabschieber[1].PtrSchieber <> NIL then if pschieber(tabschieber[1].ptrschieber).s_schieber.visible then pschieber(tabschieber[1].ptrschieber).S_Schieber.SetFocus;
    pakmaform.mErneutstartenclick(self);
  end;
end;

procedure TVarWindow.Display_Message(message: shortstring);
begin
  messageBeep(0);
	messagedlg({$ifdef usa}'Notice: '{$else}
    {$ifdef fra}'Notice: '{$else}'Mitteilung: '{$endif}{$endif} + message, mtInformation, [mbOK], 0);
end;

{&CK2}
function TVarWindow.Check_Msgfile: Integer;{&CK-:jetzt Funktion}
var 
  msgfile: textfile;
  line: shortstring;
  varnr: Integer;{&CK-:neu}
	str: PChar;
begin
  assignfile(msgfile, var_msgfile);
  {$I-} reset(msgfile);{$I+}
  if IOResult = 0 then
  begin
    readln(msgfile, line);
    Display_Message(line);
    readln(msgfile, varnr);{&CK-:ab hier neue Zeilen bzw. neue Reihenfolge}
		closefile(msgfile);

    datei_loeschen(var_msgfile);{&SB117: geändert}

    Check_Msgfile := varnr;
  end
  else Check_Msgfile := 0;
end;

procedure TVarWindow.read_datfile;
var 
  Source: textfile;
  c, cc, breite, x: Integer;
	line: shortstring;
	str: array[0..entry * 5] of Char;
  localhandle: thandle;
  str1: array[0..255] of Char;
begin
  assignfile(Source, var_datfile);
	{$I-} reset(Source);{$I+}
  if ioresult = 0 then
  begin
    c := 0;

    curr_max := -1;{&SB92: neu}

    while not EOF(Source) do
    begin
			readln(Source, line);
			if trim(line) <> '' then
			begin
        INC(c);

        for cc := 1 to 5 do
        {&SB92: neu}
        begin
          inc(curr_max);
					StrPCopy(@str1, trim(COPY(line, 1,entry)));
          anz_reihen := (curr_max) div 5 + 1;
          {        new(grenzen[curr_max]);}

          sgvars.cells[curr_max mod 5, curr_max div 5 + 1] := strpas(str1);
					if ((curr_max + 1) mod 5 = 0) and (strlen(str1) = 0) then sgvars.cells[curr_max mod 5, curr_max div 5 + 1] := sgvars.cells[(curr_max - 2) mod 5, (curr_max - 2) div 5 + 1];

          line := COPY(line, entry + 1,length(line));
        end;

(*        FOR cc:=1 TO 5 DO
				BEGIN
					StrPCopy(@str, trim(COPY(line,1,entry)));
					SetDlgItemText(handle, (c-1)*5+cc+999, str);
					line:=COPY(line,entry+1,length(line));
				END;*) {&SB92: ausgeklammert}
			end;
		end;
		closefile(Source);
		sgvars.rowcount := maximum(2,(curr_max + 1) div 5 + 1);
		Constraints.MaxHeight := (curr_max + 1) div 5 * (sgVars.DefaultRowHeight + 1) + 94 + Height - ClientHeight - 27;
		if curr_max <> -1 then
		begin
			sgVars.ScrollBars := ssVertical;
			Constraints.MinHeight := 95 + Height - ClientHeight - 27 + sgVars.DefaultRowHeight;
		end
		else
		begin
			sgVars.ScrollBars := ssNone;
			Constraints.MinHeight := 94 + Height - ClientHeight - 27;
		end;
(*		if curr_max = -1 then sgvars.Height := 24
		else sgvars.Height := minimum(sgvars.rowcount, max_anz_reihen + 1) * (sgvars.defaultrowheight + 1) + 4;
		if sgvars.rowcount > max_anz_reihen + 1 then
		begin
			Width := 556;
			sgvars.Width := 532;
		end
		else
		begin
			Width := 540;
			sgvars.Width := 516;
		end;
		clientheight := 38 + sgvars.Height;*)
	end;
end;

{&CK2}
procedure TVarWindow.write_datfile;
var 
  d: textfile;
  c, cc: Integer;
  line, eintrag: shortstring;
  str: array[0..entry] of Char;
  str1: array[0..255] of Char;
begin
  line := '';
	assignfile(d, var_datfile);
	rewrite(d);
  for c := 0 to 5 * anz_reihen - 1 do
  begin
    if c <= curr_max then eintrag := addZero(sgvars.cells[c mod 5, c div 5 + 1])
    else eintrag := '';{&SB92: geändert}

    while length(eintrag) < entry do eintrag := eintrag + ' ';
		line := line + eintrag;
    if (c + 1) mod 5 = 0 then
    begin
      if trim(line) <> '' then writeln(d, line);
      line := '';
    end;
  end;
  closefile(d);
	fpakrang.write_wrkfile;
end;

procedure Tvarwindow.bokClick(Sender: TObject);
begin
	ModalResult := mrOK;
  Close;
end;

procedure Tvarwindow.FormActivate(Sender: TObject);
begin
	pakmaform.topausgabe := -1;
	aendere_hauptmenue(id_menue_vars);{&SB9: ersetzt obige ausgeklammerte Anweisung}
	read_datfile;
	bvorgabe.Enabled := (goediting in sgvars.options) and (anz_reihen > 0);
	bletzterwert.Enabled := (goediting in sgvars.options) and (anz_reihen > 0);
	FormResize(Self);
end;

procedure Tvarwindow.FormDeactivate(Sender: TObject);
begin
	if ModalResult = mrIgnore then Exit;
	TryClose;
end;

procedure Tvarwindow.bneuClick(Sender: TObject);
begin
	sgVars.ScrollBars := ssVertical;
	if anz_reihen = 0 then sgvars.rowcount := 2
	else sgvars.rowcount := sgvars.rowcount + 1;
	inc(anz_reihen);
	inc(curr_max, 5);
(*	sgvars.Height := minimum(sgvars.rowcount, max_anz_reihen + 1) * (sgvars.defaultrowheight + 1) + 4;
	if sgvars.rowcount > max_anz_reihen + 1 then
	begin
		Width := 556;
		sgvars.Width := 532;
	end
	else
	begin
		Width := 540;
		sgvars.Width := 516;
	end;
	clientheight := 38 + sgvars.Height;*)
	Constraints.MaxHeight := Constraints.MaxHeight + sgVars.DefaultRowHeight + 1;
	Height := Height + sgVars.DefaultRowHeight + 1;
	Constraints.MinHeight := Maximum(Constraints.MinHeight, 94 + Height - ClientHeight - 27 + sgVars.DefaultRowHeight + 1);
	bvorgabe.Enabled := True;
	bletzterwert.Enabled := True;
end;

procedure Tvarwindow.bletzterwertClick(Sender: TObject);
var 
  c: Integer;
begin
  for c := 1 to sgvars.RowCount - 1 do sgvars.Cells[4,c] := sgvars.Cells[3,c]
end;

procedure Tvarwindow.bvorgabeClick(Sender: TObject);
var 
  c: Integer;
begin
  for c := 1 to sgvars.RowCount - 1 do sgvars.Cells[4,c] := sgvars.Cells[2,c]
end;

procedure Tvarwindow.FormCloseQuery(Sender: TObject;
  var CanClose: Boolean);
begin
	if modalResult = mrOK then CanClose := TryClose else
	begin
		Datei_Kopieren(TD + '\start.alt', var_datfile);
    read_datfile;
		check_prgfile;
		CanClose := True;
	end;
	ModalResult := mrIgnore;
	if CanClose then Datei_Loeschen(TD + '\start.alt');
end;

procedure Tvarwindow.FormResize(Sender: TObject);
begin
	bOK.Left := ClientWidth - 171;
	bAbbruch.Left := ClientWidth - 83;
	sgvars.Width := ClientWidth - 16;
	sgvars.Height := ClientHeight - 43;
	sgvars.colwidths[1] := sgVars.ClientWidth - sgVars.ColWidths[0] - sgVars.ColWidths[2] - sgVars.ColWidths[3] - sgVars.ColWidths[4] - 5;
end;

procedure Tvarwindow.bAbbruchClick(Sender: TObject);
begin
	Close;
end;

function Tvarwindow.TryClose: Boolean;
begin
	write_datfile;
	check_prgfile;
	Pakglob.Create_incfiles;
	if not (pakmaform.entwicklungsmodus and compiler_vorhanden) and (goediting in sgvars.options) and not checkstartwerte then
	begin
		messagedlg('Die Startwerte enthalten neben reinen Zahlen auch Formeln und/oder Variablenbezüge. Zum Bearbeiten der Startwerte im Sofortstart-Modus sind allerdings nur Zahlen erlaubt. Bitte Startwerte ändern.',
			mtInformation, [mbOK], 0);
		Datei_Kopieren(TD + '\start.alt', var_datfile);
		read_datfile;
		check_prgfile;
		TryClose := False;
	end
	else
	begin
		TryClose := True;
		glob_changed := True;
	end;
end;

end.