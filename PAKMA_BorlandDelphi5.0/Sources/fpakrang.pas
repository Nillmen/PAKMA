unit fpakrang;

interface

uses
	Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
	StdCtrls, Buttons, Grids, PakConst, PakGlob, Pakobj, msutils, elemente, AutoScaleCheckBox;

const
	{&CK3: Bezeichner fÅr Resourcen nach PAKCONST verschoben}
	max = Variable_MaxAnzahl{&CK11: Notwendige Kopplung an Konstante aus PAKCONST. };
	entry = 20;
	formelentry = 90;
	max_anz_reihen = Variable_MaxAnzahl;{&SB84: neu}

type
	TBereichsgrenzenDaten = record
		namen: array[1..3] of String;
		Variablen, Formeln: array[1..Variable_MaxAnzahl] of ShortString;
		AutoSkalierung: array[1..Variable_MaxAnzahl] of Integer;
		ManuelleWerte: array[1..Variable_MaxAnzahl] of record
			Links: String[Entry];
			Rechts: String[Entry];
		end;
	end;
	Tbereichsgrenzen = class(TForm)
		sggrenzen: TStringGrid;
    bOK: TButton;
		bAbbruch: TButton;
		procedure FormCreate(Sender: TObject);
		procedure FormClose(Sender: TObject; var Action: TCloseAction);
		procedure FormActivate(Sender: TObject);
		procedure FormDeactivate(Sender: TObject);
		procedure FormCloseQuery(Sender: TObject; var CanClose: Boolean);
		procedure FormDestroy(Sender: TObject);
		procedure sggrenzenTopLeftChanged(Sender: TObject);
		procedure sggrenzenKeyPress(Sender: TObject; var Key: Char);
		procedure sggrenzenSetEditText(Sender: TObject; ACol, ARow: Integer;
			const Value: String);
		procedure sggrenzenDrawCell(Sender: TObject; ACol, ARow: Integer;
			Rect: TRect; State: TGridDrawState);
		procedure sggrenzenMouseDown(Sender: TObject; Button: TMouseButton;
			Shift: TShiftState; X, Y: Integer);
    procedure FormResize(Sender: TObject);
    procedure bOKClick(Sender: TObject);
    procedure bAbbruchClick(Sender: TObject);
	private
		{ Private-Deklarationen }
	public
		Daten: TBereichsgrenzenDaten;
		cAutoSkalierung: array[1..max_anz_reihen] of TAutoScaleCheckBox;
		AlleAutoSkalieren: Integer;
		NichtUpdate: Boolean;
		procedure no_file(s: shortstring);
		function Substitute_file(s: shortstring): Boolean;
		procedure updatemenu;
		procedure switchto_1;
		procedure switchto_2;
		procedure switchto_3;
    procedure arrange(no: Integer; s: Boolean);
		procedure copyto_1;
    procedure copyto_2;
    procedure copyto_3;
    procedure swapwith_1;
    procedure swapwith_2;
		procedure swapwith_3;
    procedure rename_set;
    procedure add_newvar;
		procedure del_var;
		procedure edit_var;
		procedure load;
    procedure save;
		procedure cleanup;
    procedure scale_all;
		procedure scale_single;
		procedure cAutoSkalierungChanged(Sender: TObject);
		procedure save_grenzen(n: Integer; min, max: Real48);
		{ Public-Deklarationen }
	end;

procedure getrange(n, anzvar: Integer; var min, max: Real48);
procedure CheckGrenzen(var min, max: Real48);
procedure disable_referenz(n: Integer);{&SB96: neu}
procedure write_wrkfile;{&CK5:aus der Objektkapselung gelîst}
procedure check_prgfile;{&CK5:aus der Objektkapselung gelîst}
procedure Display_Message(message: shortstring);
procedure Check_Msgfile;
procedure read_datfile(Bereichsgrenzen: TBereichsgrenzen; var Daten: TBereichsgrenzenDaten; var sgGrenzen: TStringGrid);
procedure write_datfile(Bereichsgrenzen: TBereichsgrenzen; var Daten: TBereichsgrenzenDaten; var sgGrenzen: TStringGrid);
procedure AutoSkaliere(n: Integer; var Daten: TBereichsgrenzenDaten; var sgGrenzen: TStringGrid);
procedure SetzeBereichsgrenzen(Bereichsgrenzen: TBereichsgrenzen; var Daten: TBereichsgrenzenDaten; var sgGrenzen: TStringGrid);
function Check_DoppelteVariablen: Boolean;

	//var	bereichsgrenzen: Tbereichsgrenzen;

implementation

uses fpakout, pakmain, paksave, frename, fneuvar, fdelvar, fscalvar, finfodlg, relem, pakbalk, pakgraf, pakzeig,
	fdebug, Math, feditvar;

{$R *.DFM}
var curr_max, curr: Integer;

procedure getrange(n, anzvar: Integer; var min, max: Real48);
var
	v: Real48;
	f: Boolean;
	values: file;
begin
	f := True;
	assignfile(values, valuefile);
	{$I-} reset(values, 6);{$I+}
	if ioresult = 0 then
	begin
		repeat
			{$I-} seek(values, n - 0);
			if ioresult = 0 then blockread(values, v, 1);
			{$I+}
			if ioresult = 0 then
			begin
				if f then
				begin
					min := v;
					max := v;
					f := False;
				end;
				if v > max then max := v;
				if v < min then min := v;
			end;
			n := n + anzvar + 1;{%B3 +1 angef¸gt sonst geht's nicht}
		until n > filesize(values);
		closefile(values);
	end;
end;

procedure CheckGrenzen(var min, max: Real48);
var
	dmax, dmin, nmin, nmax, maxd: Real48;
	c: longint;
	function ZExp(n: longint): longint;
	begin
		if n = 0 then zexp := 1
		else zexp := 10 * ZExp(n - 1);
	end;
begin
	maxd := Math.max(abs(min), abs(max)) * 0.75;
	if maxd <> 0 then
	begin
		c := 0;
		while maxd <= 1 do
		begin
			inc(c);
			maxd := maxd * 10;
		end;
		max := round(max * power(10, c)) / power(10, c);
		min := round(min * power(10, c)) / power(10, c);
	end;
(*	maxd := Abs((Max - Min) * 0.75);
	C := 0;
	repeat
		Inc(C);
		nmin := Trunc(Min * ZExp(C)) / maximum(1,ZExp(C));
		nmax := Trunc(Max * ZExp(C)) / maximum(1,ZExp(C));
		dmax := abs(NMax - Max);
		dmin := abs(NMin - Min);
	until ((dmax <= maxd) and (dmin <= maxd)) or (C > 8);
	C := 0;
	repeat
		Inc(C);
	until (Abs(Frac(nMax * ZExp(C))) >= 1E-8) or (frac(nmax * zexp(c)) = -1) or (c > 8);
	while NMax < Max do NMax := ((NMax * ZExp(c)) + ZExp(c - 1)) / maximum(1,ZExp(c));
	C := 0;
	repeat
		Inc(C);
	until (Abs(Frac(nMin * ZExp(C))) >= 1E-8) or (frac(nmin * zexp(c)) = -1) or (c > 8);
	while NMin > Min do NMin := ((NMin * ZExp(c)) - ZExp(c - 1)) / maximum(1,ZExp(c));
	max := nmax;
	min := nmin;*)
end;

procedure TBereichsgrenzen.save_grenzen(n: Integer; min, max: Real48);
var
	Source, dest: TextFile;
	line, line2, h, pl: String;
	c, curr: Integer;
begin
	with Daten do
	begin
		assignfile(Source, range_datfile);
    rename(Source, range_tempfile);
    reset(Source);
    assignfile(dest, range_datfile);
    rewrite(dest);
		for c := 1 to 4 do
		begin
			readln(Source, line);
			writeln(dest, line);
    end;
    val(line, curr, c);
    for c := 1 to (n - 1) * 3 + curr - 1 do
    begin
			readln(Source, line);
      writeln(dest, line);
    end;
		readln(Source, line);
    line2 := COPY(line, 1, entry);
		pl := sgGrenzen.cells[2, n];
    while length(pl) < entry do pl := pl + ' ';
    line2 := line2 + pl;
    str(min: 4: 4, h);
    while length(h) < entry do h := h + ' ';
    line2 := line2 + h;
		str(max: 4: 4, h);
		while length(h) < entry do h := h + ' ';
		line2 := line2 + h;
		pl := sggrenzen.cells[5, n];
		while length(pl) < entry do pl := pl + ' ';
		line2 := line2 + pl;
		Pl := ManuelleWerte[n].Links;
		Pl := copy(Pl, 1, Entry);
		while length(pl) < entry do pl := pl + ' ';
		Line2 := Line2 + Pl;
		Pl := ManuelleWerte[n].Rechts;
		Pl := copy(Pl, 1, Entry);
		while length(pl) < entry do pl := pl + ' ';
		Line2 := Line2 + Pl;
		Pl := Stri(AutoSkalierung[n]);
		while Length(Pl) < Entry do Pl := Pl + ' ';
    Line2 := Line2 + Pl;
		writeln(dest, line2);
    while not EOF(Source) do
    begin
			readln(Source, line);
			writeln(dest, line);
		end;
    closefile(Source);
    closefile(dest);

    datei_loeschen(range_tempfile);{&SB125: ge‰ndert}
	end;
end;

procedure disable_referenz(n: Integer);{&SB96: neu}
var
  Source, dest: Text;
  line, line2, h: String;
  c, curr: Integer;
begin
  assignfile(Source, range_datfile);
  rename(Source, range_tempfile);
  reset(Source);
  assignfile(dest, range_datfile);
  rewrite(dest);
  for c := 1 to 4 do
  begin
		readln(Source, line);
    writeln(dest, line);
	end;
  val(line, curr, c);
  for c := 1 to (n - 1) * 3 + curr - 1 do
  begin
    readln(Source, line);
    writeln(dest, line);
  end;
  readln(Source, line);
  line2 := COPY(line, entry + 1,entry);
  if (trim(line2) <> '') and (copy(line2, 1,2) <> '//') then line2 := copy(line, 1,entry) + '//' + copy(line2, 1,entry - 2) +
      copy(line, 2 * entry + 1, 6 * entry)
  else line2 := line;
  writeln(dest, line2);
	while not EOF(Source) do
	begin
		readln(Source, line);
		writeln(dest, line);
  end;
  closefile(Source);
  closefile(dest);

	datei_loeschen(range_tempfile);{&SB125: ge‰ndert}
end;

procedure Tbereichsgrenzen.FormCreate(Sender: TObject);
var Zaehler: Integer;
begin
	Datei_Kopieren(range_datfile, TD + '\bereich.alt');
	NichtUpdate := True;
	with Daten do
	begin
		left := rangef_rect.left;
		top := rangef_rect.top;
		Width := rangef_rect.Width;
		Height := rangef_rect.Height;
		sgGrenzen.Width := ClientWidth - 16;
		sgGrenzen.Height := ClientHeight - 43;
		sgGrenzen.ColWidths[0] := 100;
		sgGrenzen.ColWidths[1] := 56;
		for Zaehler := 2 to 5 do sgGrenzen.ColWidths[Zaehler] := 95;
		sgGrenzen.ColWidths[5] := sgGrenzen.ClientWidth - sgGrenzen.ColWidths[0] - sgGrenzen.ColWidths[1] - 3*sgGrenzen.ColWidths[2] + 10;
		for Zaehler := 1 to max_anz_reihen do
		begin
			cAutoSkalierung[Zaehler] := TAutoScaleCheckBox.Create(Self);
			cAutoSkalierung[Zaehler].Tag := Zaehler;
			cAutoSkalierung[Zaehler].OnChanged := cAutoSkalierungChanged;
			cAutoSkalierung[Zaehler].Visible := False;
			cAutoSkalierung[Zaehler].Name := 'cAutoSkalierung' + Stri(Zaehler);
			cAutoSkalierung[Zaehler].Left := sgGrenzen.Left + 3 + sgGrenzen.ColWidths[0] + (sgGrenzen.ColWidths[1] - cAutoSkalierung[Zaehler].Width) div 2;
			cAutoSkalierung[Zaehler].Top := sgGrenzen.Top + 2 + (sgGrenzen.DefaultRowHeight + 1) * Zaehler + (sgGrenzen.DefaultRowHeight - cAutoSkalierung[Zaehler].Height) div 2;
			cAutoSkalierung[Zaehler].Parent := Self;
			cAutoSkalierung[Zaehler].Hint := 'Links: an/aus; rechts: (n)normal, stets mit (0), symmetrisch (±)|';
		end;
		sggrenzen.cells[0,0] := 'Variable';
		sggrenzen.cells[1,0] := {$ifdef usa}'Auto. scaled' {$else}'Autoskal.'{$endif};
		sggrenzen.cells[2,0] := {$ifdef usa}'Reference' {$else}'Referenz'{$endif};
		sggrenzen.cells[3,0] := {$ifdef usa} 'left/lower' {$else}'links/unten'{$endif};
		sggrenzen.cells[4,0] := {$ifdef usa} 'right/upper'{$else}'rechts/oben'{$endif};
		sggrenzen.cells[5,0] := {$ifdef usa} 'Notation'{$else}'Bezeichnung'{$endif};
		curr := 0;
		curr_max := 0;
	end;
	AlleAutoSkalieren := 0;
	NichtUpdate := False;
end;

procedure Tbereichsgrenzen.FormClose(Sender: TObject;
	var Action: TCloseAction);
var
	alt_aendern_gr: Boolean;
	pz: Longint;
	procedure neu_zeichnen(fenster: tgedit);
  begin
		fenster.neu_zeichnen;
		fenster.neu_zeichnen;
  end;
begin
(*  alt_aendern_gr := aendern_gr;{&SB58a: neu}
	aendern_gr := True;

  for pz := 0 to pakmaform.ausgaben^.Count - 1 do neu_zeichnen(pakmaform.ausgaben^.items[pz]);
  if not pakmaform.global_zwischenspeichern then for pz := 0 to pakmaform.ausgaben^.Count - 1 do neu_zeichnen(pakmaform.ausgaben^.items[pz]);

  aendern_gr := alt_aendern_gr;{&SB58a: neu}*)
  aendere_hauptmenue(id_menue_standard);
	pakmaform.bereichsgrenzen := NIL;
	rangef_rect.left := left;
	rangef_rect.top := top;
	rangef_rect.Width := Width;
	rangef_rect.Height := Height;
  action := cafree;
	if hkern <> 0 then
	begin
		pakmaform.SetFocus;
		if tabschieber[1].PtrSchieber <> NIL then if pschieber(tabschieber[1].ptrschieber).s_schieber.visible then pschieber(tabschieber[1].ptrschieber).S_Schieber.SetFocus;
	end;
end;

procedure read_datfile(Bereichsgrenzen: TBereichsgrenzen; var Daten: TBereichsgrenzenDaten; var sgGrenzen: TStringGrid);
var
	Source: textfile;
	old_max, c, cc, breite, x, spalte: Integer;
	line, temp: string;
	str1: array[0..105] of Char;
begin
	if Bereichsgrenzen <> nil then Bereichsgrenzen.NichtUpdate := True;
	with Daten do
	begin
		assignfile(Source, range_datfile);
		{$i-}
		reset(Source);
		{$i+}
		if ioresult = 0 then
		begin
			for c := 1 to 3 do readln(Source, Namen[c]);
			readln(Source, line);

			{  line:=convert_umlaute(line);} {&SB41: ausgeklammert}

			if curr = 0 then val(line, curr, c);
			c := maximum(minimum(c, 3), 1);
			if Bereichsgrenzen <> nil then Bereichsgrenzen.updatemenu;
			old_max := curr_max;
			curr_max := -1;
			while not EOF(Source) do for c := 1 to 3 do
				begin
					readln(Source, line);

					{    line:=convert_umlaute(line);} {&SB41: ausgeklammert}

					if (c = curr) and (line <> '') then
					begin
						for cc := 1 to 5 do
						begin
							INC(curr_max);
							{        StrPCopy(@str1, trim(COPY(line,1,entry)));}
							if curr_max mod 5 > 0 then spalte := curr_max mod 5 + 1 else spalte := 0;
							if spalte = 0 then
							begin
								temp := trim(COPY(line, 1,entry));
								Daten.Variablen[curr_max div 5 + 1] := temp;
								if pos('=', temp) <> 0 then	sggrenzen.cells[spalte, curr_max div 5 + 1] := copy(temp, 1, pos('=', temp))
								else sggrenzen.cells[spalte, curr_max div 5 + 1] := temp;
							end
							else sggrenzen.cells[spalte, curr_max div 5 + 1] := trim(COPY(line, 1,entry));
							line := COPY(line, entry + 1,length(line));
						end;
						temp := trim(COPY(line, 1,entry));
						if temp = '' then ManuelleWerte[curr_max div 5 + 1].Links := sgGrenzen.Cells[3, curr_max div 5 + 1] else ManuelleWerte[curr_max div 5 + 1].Links := temp;
						line := COPY(line, entry + 1,length(line));
						temp := trim(COPY(line, 1,entry));
						if temp = '' then ManuelleWerte[curr_max div 5 + 1].Rechts := sgGrenzen.Cells[4, curr_max div 5 + 1] else ManuelleWerte[curr_max div 5 + 1].Rechts := temp;
						line := COPY(line, entry + 1,length(line));
						temp := trim(COPY(line, 1,entry));
						AutoSkalierung[curr_max div 5 + 1] := Vali(trim(temp));
						if Bereichsgrenzen <> nil then
						begin
							Bereichsgrenzen.cAutoskalierung[curr_max div 5 + 1].AutoScale := (AutoSkalierung[curr_max div 5 + 1] mod 128) <> 0;
							Bereichsgrenzen.cAutoskalierung[curr_max div 5 + 1].Mode := TAutoScaleMode(AutoSkalierung[curr_max div 5 + 1] div 256);
							Bereichsgrenzen.cAutoskalierung[curr_max div 5 + 1].Locked := ((AutoSkalierung[curr_max div 5 + 1] mod 256) div 128) = 1;
							Daten.AutoSkalierung[curr_max div 5 + 1] := 128 * Integer(Bereichsgrenzen.cAutoskalierung[curr_max div 5 + 1].Locked) + Integer(Bereichsgrenzen.cAutoskalierung[curr_max div 5 + 1].AutoScale) + Integer(Bereichsgrenzen.cAutoskalierung[curr_max div 5 + 1].Mode) * 256;
						end;
						line := COPY(line, entry + 1,length(line));
						temp := trim(COPY(line, 1,formelentry));
						Daten.Formeln[curr_max div 5 + 1] := temp;
					end;
				end;
			closefile(Source);
			sggrenzen.rowcount := maximum(2,(curr_max + 1) div 5 + 1);
			if Bereichsgrenzen <> nil then with Bereichsgrenzen do
			begin
				for c := 1 to max_anz_reihen do cAutoSkalierung[c].Visible := (curr_max + 1) div 5 >= c;
				Constraints.MaxHeight := (curr_max + 1) div 5 * (sgGrenzen.DefaultRowHeight + 1) + 94 + Height - ClientHeight - 27;
				if curr_max <> -1 then
				begin
					sgGrenzen.ScrollBars := ssVertical;
					Constraints.MinHeight := 95 + Height - ClientHeight - 27 + sgGrenzen.DefaultRowHeight;
				end
				else
				begin
					sgGrenzen.ScrollBars := ssNone;
					Constraints.MinHeight := 94 + Height - ClientHeight - 27;
				end;
	(*			if curr_max = -1 then sggrenzen.Height := 24
				else sggrenzen.Height := minimum(sggrenzen.rowcount, max_anz_reihen + 1) * (sggrenzen.defaultrowheight + 1) + 4;
				if sggrenzen.rowcount > max_anz_reihen + 1 then
				begin
					Width := 595;
					sggrenzen.Width := 571;
				end
				else
				begin
					Width := 579;
					sggrenzen.Width := 555;
				end;
				clientheight := 16 + sggrenzen.Height;*)
				updatemenu;
			end;

		{  FOR c:=curr_max+1 TO old_max DO editbox[c].done;
			FOR c:=curr_max DIV 5+6 TO old_max DIV 5+5 DO textbox[c].done;} {&SB84: ausgeklammert}
		end;
		if Bereichsgrenzen <> nil then
		begin
			Bereichsgrenzen.NichtUpdate := False;
			Bereichsgrenzen.sggrenzenTopLeftChanged(Bereichsgrenzen);
		end;
	end;
end;

procedure write_datfile(Bereichsgrenzen: TBereichsgrenzen; var Daten: TBereichsgrenzenDaten; var sgGrenzen: TStringGrid);
var
	Source, dest: textfile;
	c, cc, ccc, spalte: Integer;
	line, pl: string;
	str1: array[0..entry] of Char;
begin
	if not fileexists(range_datfile) then exit;
	with Daten do
	begin
		assignfile(Source, range_datfile);
		rename(Source, range_tempfile);
		reset(Source);
		assignfile(dest, range_datfile);
		rewrite(dest);
		for c := 1 to 3 do writeln(dest, Namen[c]);
		writeln(dest, curr);
		for c := 1 to 4 do readln(Source, line);
		while not EOF(Source) do
		begin
			for c := 1 to 3 do
			begin
				readln(Source, line);

				{      line:=convert_umlaute(line);} {&SB41: ausgeklammert}

				if c = curr then
				begin
					pl := trim(COPY(line, 1,entry));
					cc := -5;
					repeat
						cc := cc + 5;

						if cc <= curr_max then strpcopy(str1, Daten.Variablen[cc div 5 + 1]);{&SB84: ge‰ndert}

					until (trim(StrPas(str1)) = pl) or (cc > curr_max);
					if {convert_umlaute(}trim(StrPas(str1)){)} = pl then
					{&SB41: ge‰ndert}
					begin
						line := COPY(line, 1,entry);
						for ccc := 1 to 4 do
						begin
							if (cc + ccc) mod 5 > 0 then spalte := (cc + ccc) mod 5 + 1 else spalte := 0;
							if cc + ccc <= curr_max then
							begin
								if spalte = 0 then strpcopy(str1, Daten.Variablen[(cc + ccc) div 5 + 1])
								else strpcopy(str1, addZero(sggrenzen.cells[spalte, (cc + ccc) div 5 + 1]))
							end
							else strpcopy(str1, '');{&SB84: ge‰ndert}
							pl := {convert_umlaute(}StrPas(str1){)};{&SB41: ge‰ndert}
							while length(pl) < entry do pl := pl + ' ';
							line := line + pl;
						end;
						Pl := addZero(ManuelleWerte[cc div 5 + 1].Links);
						Pl := copy(Pl, 1, Entry);
						while length(pl) < entry do pl := pl + ' ';
						Line := Line + Pl;
						Pl := addZero(ManuelleWerte[cc div 5 + 1].Rechts);
						Pl := copy(Pl, 1, Entry);
						while length(pl) < entry do pl := pl + ' ';
						Line := Line + Pl;
						Pl := Stri(AutoSkalierung[cc div 5 + 1]);
						while Length(Pl) < Entry do Pl := Pl + ' ';
						Line := Line + Pl;
						Pl := Daten.Formeln[cc div 5 + 1];
						while Length(Pl) < FormelEntry do Pl := Pl + ' ';
						Line := Line + Pl;
					end;
				end;
				writeln(dest, line);
			end;
		end;
		closefile(Source);
		closefile(dest);

		datei_loeschen(range_tempfile);{&SB120: ge‰ndert}
	end;
end;

procedure write_wrkfile;{CK5: Objekt-Kapselung aufgehoben}

  function substitute(s: shortstring): String;
	var
    Source: Text;
		p, q, err: Integer;
    Value: Real48;
    connectors: set of Char;
    varname, line: shortstring;
    found: Boolean;
  begin
		connectors := ['*', '/', '+', '-', '^', '(', ')'];
    assignfile(Source, editor_wrkfile);
		{$I-} reset(Source);{$I+}
    if ioresult = 0 then
    begin
      p := 0;
			repeat
        repeat
					INC(p)
				until (s[p] in ['A'..'z']) or (p > length(s));
        if s[p] in ['A'..'z'] then
				begin
          q := p;
					repeat
						INC(q)
					until (s[q] in connectors) or (q > length(s));
          varname := trim(COPY(s, p, q - p));
          reset(Source);
					found := False;
          while (not EOF(Source)) and (not found) do
					begin
            readln(Source, line);
						if pos(':=', line) > 0 then
            begin
              if gross(varname) = gross(trim(COPY(line, 8,pos(':=', line) - 8))) then
              {&SB81: ge‰ndert}
							begin
                line := trim(COPY(line, pos(':=', line) + 2,length(line)));
                line := trim(COPY(line, 1,length(line) - 1));
                val(line, Value, err);
                if err = 0 then 
                begin
									s := COPY(s, 1,p - 1) + line + COPY(s, q, length(s));
                  found := True;
								end;
              end;
            end;
					end;
          p := q - 1;
        end;
			until p >= length(s);
      closefile(Source);
    end;

    assignfile(Source, var_datfile);
    {$I-} reset(Source);{$I+}
		if ioresult = 0 then
    begin
			p := 0;
      repeat
				repeat
          INC(p)
				until (p > length(s)) or (s[p] in ['A'..'z']);
        if (s[p] in ['A'..'z']) and not ((s[p] in ['e', 'E']) and (s[p - 1] in ['0' .. '9']) and  (s[p + 1] in ['0' .. '9', '+', '-'])) then
				begin
          q := p;
					repeat
						INC(q)
					until (q > length(s)) or (s[q] in connectors);
					varname := trim(COPY(s, p, q - p));
					reset(Source);
          found := False;
					while (not EOF(Source)) and (not found) do
          begin
            readln(Source, line);
						if pos(gross(varname), gross(line)) > 0 then
            {&SB81: ge‰ndert}
            begin
              line := trim(COPY(line, length(line) - 2 * entry, 2 * entry));
              val(line, Value, err);
              if err = 0 then
              begin
								s := copy(s, 1,p - 1) + line + copy(s, q, length(s));
                found := True;
							end;
            end;
					end;
          p := q - 1;
        end;
      until p >= length(s);
			closefile(Source);
    end;
    substitute := s;
  end;
  function eval(s: shortstring): String;
  const
    max = 9;
    fnk = 4;
    order: array[1..max] of shortstring = ('sin', 'cos', 'tan', 'ln', '^', '*', '/', '+', '-');
  var
		c, p, q, r, err: Integer;
    a1, a2: Real48;
    connectors: set of Char;
    error: Boolean;
  begin
		error := False;
    if s[1] = '-' then s := '0' + s;
		connectors := ['*', '/', '+', '-', '^'];
		p := pos('(', s);
		while (p > 0) and not error do
		begin
			q := p;
			c := 1;
      repeat
				INC(q);
        if s[q] = '(' then INC(c);
        if s[q] = ')' then DEC(c);
      until (c = 0) or (q > length(s));
			error := c <> 0;
      if not error then s := trim(COPY(s, 1,p - 1)) + eval(trim(COPY(s, p + 1,q - p - 1))) + trim(COPY(s, q + 1,length(s)));
      p := pos('(', s);
    end;
		if not error then for c := 1 to max do
      begin
        p := pos(order[c], s);
        if (order[c] = '-') and ((p = 1) or ((p>0) and (s[p-1] in ['e', 'E']))) then p := 0;
        while (p > 0) and not error do
        begin
					q := p;
          r := p + 1;
					repeat
            DEC(q)
					until ((s[q] in connectors) and not ((s[q] in ['+', '-']) and (s[q - 1] in ['e', 'E']))) or (q <= 0);
					if s[q] = '-' then if s[q - 1] in connectors then q := q - 1;
          repeat
            INC(r)
          until (r > length(s)) or ((s[r] in connectors) and not ((s[r] in ['+', '-']) and (s[r - 1] in ['e', 'E'])));
          if (q > 0) or (r < length(s)) then s := trim(COPY(s, 1,q)) + eval(trim(COPY(s, q + 1,r - q - 1))) + trim(COPY(s, r, length(s)))
					else
          begin
						if c > fnk then
            begin
							val(trim(COPY(s, 1,p - 1)), a1, err);
              error := err <> 0;
              if not error then val(trim(COPY(s, p + 1,length(s))), a2, err);
              error := err <> 0;
              if not error then case c of
									5: s := strr(exp(a2 * ln(a1)), -1);
									6: s := strr(a1 * a2, -1);
									7: s := strr(a1 / a2, -1);
									8: s := strr(a1 + a2, -1);
									9: s := strr(a1 - a2, -1);
								end;
						end
						else
						begin
							val(trim(COPY(s, p + length(order[c]), length(s))), a1, err);
							error := err <> 0;
							if not error then case c of
									1: s := strr(sin(a1), -1);
									2: s := strr(cos(a1), -1);
									3: s := strr(sin(a1) / cos(a1), -1);
									4: s := strr(ln(a1), -1);
								end;
						end;
					end;
					p := pos(order[c], s);
					if (order[c] = '-') and (p = 1) then p := 0;
				end;
			end;
		if error then s := {$ifdef usa}'wrong expression'{$else}
				{$ifdef fra}'Erreur d'' expression'{$else}'falscher Ausdruck'{$endif}{$endif};
		eval := s;
	end;
var
	Source, dest: Text;
	c, e1, e2: Integer;
	a1, a2: Real48;
	line, astr1, astr2, leer_referenz, newline: shortstring;
	n: array[1..3] of String[40];{&CK6:neue Deklaration}
	curr: Longint;{&CK6:neue Deklaration}
begin{write_wrkfile}
	assignfile(dest, range_wrkfile);
	rewrite(dest);
	assignfile(Source, range_datfile);
	{$i-}
	reset(Source);
	{$i+}
	if ioresult <> 0 then
	begin
		close(dest);
		exit;
	end;
	for c := 1 to 3 do readln(Source, n[c]);{&CK6:geÑndert}
	readln(Source, line);{&CK6:geÑndert}
	curr := maximum(1,minimum(3, vali(line)));{&CK6:neue Zeile}
	if curr in [1..3] then
	begin
		writeln(dest, n[curr]);
		while not EOF(Source) do for c := 1 to 3 do
			begin
				readln(Source, line);

				{      line:=convert_umlaute(line);} {&SB41: ausgeklammert}

				if c = curr then
				begin
					astr1 := trim(COPY(line, 2 * entry + 1,entry));
					astr2 := trim(COPY(line, 3 * entry + 1,entry));
					if (astr1 = '') and (astr2 = '') then astr2 := '1';
					val(eval(substitute(astr1)), a1, e1);
					val(eval(substitute(astr2)), a2, e2);
					if (e1 <> 0) and (e2 = 0) then a1 := -a2;
					if (e1 = 0) and (e2 <> 0) then a2 := -a1;
					astr1:=copy(strr(a1, entry), 1, entry - 1);
					astr2:=copy(strr(a2, entry), 1, entry - 1);
					while length(astr1) < entry do astr1 := astr1 + ' ';
					while length(astr2) < entry do astr2 := astr2 + ' ';

					if copy(line, entry + 1,2) = '//' then
					{&SB96: ge‰ndert}
					begin
						leer_referenz := '';
						while length(leer_referenz) < entry do leer_referenz := leer_referenz + ' ';
						newline := COPY(line, 1,entry) + leer_referenz + astr1 + astr2 + COPY(line, 4 * entry + 1,entry);
					end
					else newline := COPY(line, 1,2 * entry) + astr1 + astr2 + COPY(line, 4 * entry + 1,entry);
					while length(newline) < 8*entry do newline := newline + ' ';
					newline := newline + copy(line, 8*entry+1,formelentry);
					writeln(dest, newline);
				end;
			end;
  end;
  closefile(Source);
  closefile(dest);
end;

procedure check_prgfile;{&CK5: aus Objektkapselung gelîst}
var
  prg, dat: Text;
	line, ausdruck, ausdruck1, ausdruck2: shortstring;
	p, c, count_var: Integer;{&CK10:neue Variable count_var}
	liste: TStringList;
	procedure record_var(var l: textfile; s: shortstring);
	var
		a: Integer;
		line: shortstring;
		pz: Longint;
		gefunden: Boolean;
	begin
		if (length(s) > 0) and (count_var <= Variable_MaxAnzahl) then
		{&CK10:zusÑtzliche Abfrage}
		begin
			while length(s) < entry * 5 + 1 do s := s + ' ';
			gefunden := False;
			for pz := 0 to liste.Count - 1 do if gross(copy(liste.strings[pz], 1,entry)) = gross(COPY(s, 1,entry)) then gefunden := True;
			if not gefunden then
			begin
				liste.Add(s);
				INC(count_var);{&CK13a:Zeile verschoben}
				append(l);
				for a := 1 to 3 do writeln(l, s);
				closefile(l);
			end;
		end;
	end;
begin
	assignfile(dat, range_datfile);
	{$I-} reset(dat);{$I+}
	if ioresult <> 0 then
	begin
		rewrite(dat);
		writeln(dat, 'Standard');
		writeln(dat, 'Alternative 1');
		writeln(dat, 'Alternative 2');
		writeln(dat, '1');
	end;
	closefile(dat);
	assignfile(prg, editor_wrkfile);
	{$I-} reset(prg);{$I+}
	if ioresult = 0 then
	begin
		liste := TStringList.Create;
		count_var := 0;{&CK12a:10 Zeile hinzugefÅgt }
		assignfile(dat, range_datfile);
		reset(dat);
		readln(dat, line);
		for c := 0 to max do
		begin
			for p := 1 to 3 do readln(dat, line);
			if line <> '' then
			begin
				liste.add(line);
				inc(count_var);
			end;
		end;
		closefile(dat);{&CK12a:Ende}
		while not EOF(prg) do
		begin
			readln(prg, line);
			if (POS(outmarker_e, line) > 0) or (POS(outmarker_d, line) > 0) or (POS(outmarker_f, line) > 0) then
			begin
				if (POS(outmarker_e, line) > 0) then Ausdruck := convert_umlaute(COPY(line, POS(outmarker_e, line) + length(outmarker_e), Length(line)))
				else if (POS(outmarker_f, line) > 0) then Ausdruck := convert_umlaute(COPY(line, POS(outmarker_f, line) + length(outmarker_f), Length(line)))
				else Ausdruck := convert_umlaute(COPY(line, POS(outmarker_d, line) + length(outmarker_d), Length(line)));
				{ Var1, Var2, ..., VarN);}
				p := Length(Ausdruck);
				while ((Ausdruck[p] <> ')') and (p > 0)) do DEC(p);
				Ausdruck := COPY(Ausdruck, 1,P);{ Var1, Var2, ..., VarN }
				if POS(',', Ausdruck) > 0 then repeat
						Ausdruck1 := COPY(Ausdruck, 1,POS(',', Ausdruck) - 1);
						{ Var1 }
						Ausdruck := COPY(Ausdruck, POS(',', Ausdruck) + 1,Length(Ausdruck));
						{ Var2, ..., VarN }
						record_var(dat, getonlyvarname(trim(ausdruck1)));
					until Pos(',', Ausdruck) = 0;
				ausdruck := COPY(Ausdruck, 1,POS(')', Ausdruck) - 1);
				record_var(dat, getonlyvarname(trim(ausdruck)));
			end;
		end;
		closefile(prg);
		liste.Free;
	end;
end;

procedure Tbereichsgrenzen.FormActivate(Sender: TObject);
var alt_glob_changed: Boolean;
		Zaehler: Integer;
begin
	pakmaform.topausgabe := -1;
	aendere_hauptmenue(id_menue_range);
	check_prgfile;
	read_datfile(Self, Daten, sgGrenzen);
	check_msgfile;
	updatemenu;
	FormResize(Self);
end;

procedure Tbereichsgrenzen.FormDeactivate(Sender: TObject);
begin
	if ModalResult = mrIgnore then exit;
	glob_changed := True;
	SetzeBereichsgrenzen(Self, Daten, sgGrenzen);
end;

procedure SetzeBereichsgrenzen(Bereichsgrenzen: TBereichsgrenzen; var Daten: TBereichsgrenzenDaten; var sgGrenzen: TStringGrid);
var
	pz, Zaehler2: Longint;
	AltAendern_Gr, AltNicht_Paint: Boolean;

	procedure Zeichne_Element(Teil: PElement; Fenster: TGEdit);
	begin
		if not PEbene(Fenster.Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then	exit;
		if teil^.typ = ed_schieber then
		begin
			teil^.zeichnen(Fenster.animations_dc);
		end
		else if teil^.typ = ed_graph then
		begin
			PGrafenFenster(Teil).First := True;
			PGrafenFenster(Teil).Running := False;
			PGrafenFenster(Teil).GetVarData;
			PGrafenFenster(Teil).grafen_einrichten;
			teil^.zeichnen(Fenster.animations_dc);
			PGrafenFenster(Teil).update_chart(Fenster.animations_dc, true);
//      teil^.zeichnen(Fenster.hintergrund_dc);
		end
		else
		begin
			if teil.in_hintergrund_zeichnen and (teil^.typ <= ed_ausgabe) then teil^.zeichnen(Fenster.hintergrund_dc);
		end;
	end;

begin
	if Bereichsgrenzen <> nil then Bereichsgrenzen.NichtUpdate := True;
	write_datfile(Bereichsgrenzen, Daten, sgGrenzen);
	write_wrkfile;
	VarlistFeld^.Rekonfigurieren;{&CK7}
	AltAendern_Gr := Aendern_Gr;
//  Aendern_Gr := True;
	for pz := 0 to pakmaform.ausgaben^.Count - 1 do
	begin
		AltNicht_Paint := tgedit(pakmaform.ausgaben^.items[pz]).Nicht_Paint;
		tgedit(pakmaform.ausgaben^.items[pz]).Nicht_Paint := False;
		tgedit(pakmaform.ausgaben^.items[pz]).getvariabdata;
  	TGedit(pakmaform.ausgaben^.items[pz]).Loesche_Zwischenspeicherbild(TGedit(pakmaform.ausgaben^.items[pz]).Hintergrund_Canvas, True);
		tgedit(pakmaform.ausgaben^.items[pz]).BereichsgrenzenGeaendert := True;
		tgedit(pakmaform.ausgaben^.items[pz]).UpdateRange;
(*    for Zaehler2 := 0 to TGedit(pakmaform.ausgaben^.items[pz]).Liste.Count - 1 do
			Zeichne_Element(PElement(TGedit(pakmaform.ausgaben^.items[pz]).Liste.Items[Zaehler2]), TGedit(pakmaform.ausgaben^.items[pz]));*)
		tgedit(pakmaform.ausgaben^.items[pz]).Nicht_Paint := AltNicht_Paint;
	end;
	Aendern_Gr := AltAendern_Gr;
	if Bereichsgrenzen <> nil then Bereichsgrenzen.NichtUpdate := False;
end;

procedure Display_Message(message: shortstring);
begin
	messageBeep(0);
	messagedlg({$ifdef usa}'Notice: '{$else}
		{$ifdef fra}'Notice: '{$else}'Mitteilung: '{$endif}{$endif} + message, mtInformation, [mbOK], 0);
end;

procedure Check_Msgfile;
var 
  msgfile: Text;
	line: shortstring;
  str: PChar;
begin
  assignfile(msgfile, range_messagefile);
  {$I-} reset(msgfile);{$I+}
  if IOResult = 0 then
	begin
    readln(msgfile, line);
    closefile(msgfile);

    datei_loeschen(range_messagefile);{&SB117: ge‰ndert}

    Display_Message(line);
	end;
end;

procedure tbereichsgrenzen.updatemenu;
begin
	with Daten do
	begin
		pakmaform.mw1.Enabled := curr <> 1;
    pakmaform.mw1.Caption := '&1: ' + Namen[1];
    pakmaform.mk1.Enabled := curr <> 1;
    pakmaform.mk1.Caption := '          &1: ' + Namen[1];
    pakmaform.mt1.Enabled := curr <> 1;
    pakmaform.mt1.Caption := '          &1: ' + Namen[1];
		pakmaform.mw2.Enabled := curr <> 2;
    pakmaform.mw2.Caption := '&2: ' + Namen[2];
    pakmaform.mk2.Enabled := curr <> 2;
    pakmaform.mk2.Caption := '          &2: ' + Namen[2];
    pakmaform.mt2.Enabled := curr <> 2;
    pakmaform.mt2.Caption := '          &2: ' + Namen[2];
		pakmaform.mw3.Enabled := curr <> 3;
    pakmaform.mw3.Caption := '&3: ' + Namen[3];
		pakmaform.mk3.Enabled := curr <> 3;
    pakmaform.mk3.Caption := '          &3: ' + Namen[3];
    pakmaform.mt3.Enabled := curr <> 3;
		pakmaform.mt3.Caption := '          &3: ' + Namen[3];
    case curr of
      1: Caption := {$ifdef usa}'List of Indexvariables, Dataset 1: '{$else}
					{$ifdef fra}'Tableau des domaines de dÈfinition, Dataset 1: '
          {$else}'Bereichsgrenzenliste, Datensatz 1: '{$endif}{$endif} + Namen[1];
      2: Caption := {$ifdef usa}'List of Indexvariables, Dataset 2: '
          {$else}{$ifdef fra}'Tableau des domaines de dÈfinition, Dataset 2: '
          {$else}'Bereichsgrenzenliste, Datensatz 2: '{$endif}{$endif} + Namen[2];
      3: Caption := {$ifdef usa}'List of Indexvariables, Dataset 3: '{$else}
					{$ifdef fra}'Tableau des domaines de dÈfinition, Dataset 3: '
          {$else}'Bereichsgrenzenliste, Datensatz 3: '{$endif}{$endif} + Namen[3];
		end;
  end;
end;

procedure tbereichsgrenzen.switchto_1;
begin
  write_datfile(Self, Daten, sgGrenzen);
	curr := 1;
	read_datfile(Self, Daten, sgGrenzen);
end;

procedure tbereichsgrenzen.switchto_2;
begin
  write_datfile(Self, Daten, sgGrenzen);
	curr := 2;
  read_datfile(Self, Daten, sgGrenzen);
end;

procedure tbereichsgrenzen.switchto_3;
begin
  write_datfile(Self, Daten, sgGrenzen);
	curr := 3;
  read_datfile(Self, Daten, sgGrenzen);
end;

procedure tbereichsgrenzen.arrange(no: Integer; s: Boolean);

	procedure swap(var a, b: shortstring);
	var
		c: shortstring;
  begin
    c := a;
		a := b;
    b := c;
  end;
var 
  Source, dest: textfile;
  c: Integer;
  l: array[1..3] of shortstring;
begin
	with Daten do
  begin
		assignfile(Source, range_datfile);
    reset(Source);
    assignfile(dest, range_tempfile);
    rewrite(dest);
		for c := 1 to 3 do readln(Source, l[c]);
		if not s then l[no] := l[curr]
    else swap(l[no], l[curr]);
		for c := 1 to 3 do writeln(dest, l[c]);
    readln(Source, l[1]);
		writeln(dest, l[1]);
    while not EOF(Source) do
    begin
			for c := 1 to 3 do readln(Source, l[c]);
      if not s then l[no] := l[curr]
			else swap(l[no], l[curr]);
			for c := 1 to 3 do writeln(dest, l[c]);
    end;
    closefile(Source);
    closefile(dest);

    datei_loeschen(range_datfile);{&SB117: ge‰ndert}

		rename(dest, range_datfile);
  end;
end;

procedure tbereichsgrenzen.copyto_1;
begin
	write_datfile(Self, Daten, sgGrenzen);
  arrange(1,False);
	read_datfile(Self, Daten, sgGrenzen);
end;

procedure tbereichsgrenzen.copyto_2;
begin
  write_datfile(Self, Daten, sgGrenzen);
  arrange(2,False);
  read_datfile(Self, Daten, sgGrenzen);
end;

procedure tbereichsgrenzen.copyto_3;
begin
	write_datfile(Self, Daten, sgGrenzen);
	arrange(3,False);
  read_datfile(Self, Daten, sgGrenzen);
end;

procedure tbereichsgrenzen.swapwith_1;
begin
  write_datfile(Self, Daten, sgGrenzen);
  arrange(1,True);
  read_datfile(Self, Daten, sgGrenzen);
end;

procedure tbereichsgrenzen.swapwith_2;
begin
	write_datfile(Self, Daten, sgGrenzen);
  arrange(2,True);
	read_datfile(Self, Daten, sgGrenzen);
end;

procedure tbereichsgrenzen.swapwith_3;
begin
  write_datfile(Self, Daten, sgGrenzen);
  arrange(3,True);
	read_datfile(Self, Daten, sgGrenzen);
end;

procedure tbereichsgrenzen.rename_set;
var 
	Source, dest: textfile;
	line: shortstring;
  c: Integer;
  str: array[0..40] of Char;
begin
	with Daten do
  begin
    renameset.eid_oldname.Text := Namen[curr];
    renameset.eid_newname.Text := Namen[curr];
		if renameset.showmodal = mrOk then
		begin
			Namen[curr] := convert_umlaute(renameset.eid_newname.Text);{&SB41: neu}
			updatemenu;
		end;
	end;
end;

procedure tbereichsgrenzen.add_newvar;
var
	Name: array[1..entry] of Char;
	formula: array[1..100] of Char;
	dest: textfile;
	c: Integer;
	line, newformel: shortstring;
begin
	write_datfile(Self, Daten, sgGrenzen);
	assignfile(dest, range_datfile);{&CK13a:10 Zeilen hinzugefÅgt}
	reset(dest);
	for c := 1 to 3 * max + 4 do readln(dest, line);
	closefile(dest);
	if line <> '' then Messagedlg({$ifdef usa}'The maximum number of Output Variables is reached already.'
			{$else}{$ifdef fra}'Le nombre maximum des variables de sortie est dÈj‡ atteint.Apurer Tableau des variables!'
			{$else}
			'Die Maximalanzahl f¸r Ausgabevariablen ist bereits erreicht. Ggf. Variablenliste bereinigen!'{$endif}{$endif},
			mtInformation, [mbOK], 0)
	else
	begin{&CK13a:Ende}
		new_var.mode := mNeu;
		if new_var.ShowModal = mrOk then
		begin
			if (new_var.eid_var.Text <> '') and (new_var.eid_formula.Text <> '') then
			begin
				compiliert := id_nicht_compiliert;
				assignfile(dest, range_datfile);
				append(dest);
				line := trim(new_var.eid_var.Text) + '=' + trim(new_var.eid_formula.Text);
				while length(line) < entry do line := line + ' ';
				newformel := copy(line, entry + 1, length(line) - entry);
				line := copy (line, 1, entry);
				while length(line) < entry * 8 do line := line + ' ';
				for c := 1 to 3 do writeln(dest, line + newformel);
				closefile(dest);
				read_datfile(Self, Daten, sgGrenzen);
			end;
		end;
	end;{&CK12b: neue Zeile (fÅr ELSE-Teil)}
end;

procedure tbereichsgrenzen.del_var;
begin
	write_datfile(Self, Daten, sgGrenzen);
	fdel_var.showmodal;
end;

procedure tbereichsgrenzen.edit_var;
begin
	write_datfile(Self, Daten, sgGrenzen);
	fedit_var.showmodal;
end;

procedure tbereichsgrenzen.load;
var
	filename, str: array[0..200] of Char;
	Source, dest, inp: textfile;
	line, line2: shortstring;
	c: Integer;
begin
	with Daten do
  begin
    pakmaform.ladendialog.filename := '*.dat';
    pakmaform.ladendialog.filter := 'Datensatz (*.dat)|*.dat|Alle Dateien (*.*)|*.*';
    pakmaform.ladendialog.initialdir := pakmaform.lade_dir;
    pakmaform.ladendialog.filterindex := 0;
		if pakmaform.ladendialog.Execute then
    begin
      assignfile(inp, pakmaform.ladendialog.filename);
			{$I-} reset(inp);{$I+}
			if ioresult = 0 then
      begin
				readln(inp, line);
				line := line + chr(13) + chr(10) + chr(13) + chr(10) +
					{$ifdef usa}'Do You want to load the Dataset?'{$else}{$ifdef usa}'Voulez-vous charger le Dataset?'
          {$else}'Soll der Datensatz geladen werden?'{$endif}{$endif};
        if Messagedlg(line, mtConfirmation, [mbYes, mbNo], 0) = idYes then
        begin
          assignfile(Source, range_datfile);
          assignfile(dest, range_tempfile);
          reset(Source);
          rewrite(dest);
          for c := 1 to 4 do
          begin
						readln(Source, line);
            writeln(dest, line);
          end;
          while not EOF(Source) do
					begin
						for c := 1 to 3 do
            begin
              readln(Source, line);
              if c = curr then
              begin
                closefile(inp);
                reset(inp);
                readln(inp, line2);
                line2 := '';
								while not EOF(inp) and (COPY(line2, 1,entry) <> COPY(line, 1,entry)) do readln(inp, line2);
                if COPY(line, 1,entry) = COPY(line2, 1,entry) then line := line2;
              end;
              writeln(dest, line);
						end;
					end;
          closefile(Source);
          closefile(dest);
          closefile(inp);

          datei_loeschen(range_datfile);{&SB117: ge‰ndert}

          rename(dest, range_datfile);
          read_datfile(Self, Daten, sgGrenzen);
				end
        else load;
			end
      else no_file(pakmaform.ladendialog.filename);
		end;
  end;
end;

procedure tbereichsgrenzen.save;
var 
  FileName, info: array[0..200] of Char;
  Source, out: textfile;
  projekt, line: shortstring;
  c: Integer;
	s: Boolean;
begin
	with Daten do
	begin
		projekt := strpas(pakmaform.projektfullfilename);
    if projekt = '' then pakmaform.speicherndialog.filename := '*.dat'
    else
    begin
      if pos('.', projekt) = 0 then projekt := projekt + '.dat'
      else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '.dat';
      pakmaform.speicherndialog.filename := projekt;
    end;
    pakmaform.speicherndialog.filter := 'Datensatz (*.dat)|*.dat';
    pakmaform.speicherndialog.initialdir := pakmaform.lade_dir;
		if pakmaform.speicherndialog.Execute then
    begin
      if pos('.', pakmaform.speicherndialog.FileName) = 0 then pakmaform.speicherndialog.FileName := pakmaform.speicherndialog.FileName + '.dat';
      assignfile(out, pakmaform.speicherndialog.FileName);
			{$I-} reset(out);{$I+}
      s := ioresult <> 0;
			if not s then
      begin
        closefile(out);
				s := substitute_file(pakmaform.speicherndialog.filename);
      end;
			if s then
			begin
        write_datfile(Self, Daten, sgGrenzen);
				rewrite(out);
        info_dialog.mid_infofeld.Text := '';
        if info_dialog.showmodal = mrOk then line := info_dialog.mid_infofeld.Text 
				else line := '';
				writeln(out, line);
				assignfile(Source, range_datfile);
        reset(Source);
        for c := 1 to 4 do readln(Source, line);
        while not EOF(Source) do for c := 1 to 3 do
          begin
            readln(Source, line);
            if c = curr then writeln(out, line);
          end;
        closefile(Source);
				closefile(out);
			end;
    end;
  end;
end;

procedure tbereichsgrenzen.cleanup;
var
  Source, dest, check: textfile;
  line, line2: array[1..3] of shortstring;
  zeile: array[1..100] of Char;
  c: Integer;
  zaehler1, zaehler2, zaehler3, zaehler4: Longint;
  element: pelement;
	exists: Boolean;
  xachse, yachse, typ, wahlfarbe: array[1..max] of shortstring;

procedure grafen_Readdata;
var
  Source: textfile;
  line, temp: shortstring;
	c, farb_pos, typ_pos: Integer;
begin
  for c := 1 to pakgraf.max do
	begin
    xachse[c] := '';
    yachse[c] := '';
		typ[c] := {$ifdef fra}'Lignes'{$else}{$ifdef usa}'Lines'{$else}'Linien'{$endif}{$endif};
		wahlfarbe[c] := {$ifdef fra}'noir'{$else}{$ifdef usa}'black'{$else}'schwarz'{$endif}{$endif};
  end;
  assignfile(Source, graphdat_file);
  {$I-} reset(Source);{$I+}
	c := 0;
  if ioresult = 0 then
	begin
    while not EOF(Source) do
    begin
      INC(c);
      readln(Source, line);
{%PK folgende ‰nderungen mit temp wurden eingf¸gt, um den Stapel zu entlasten,
      da PAKMA wiederholt wegen Stapel¸berlauf bei trim-Funkton abgest¸rzt ist.
			Hoffentlich n¸tzt es was!}
			temp := COPY(line, 1,entry);
      xachse[c] := trim(temp);
      temp := COPY(line, entry + 1,entry);
			yachse[c] := trim(temp);
			temp := trim(COPY(line, 2 * entry + 1,entry));

{&VU Phan 01: Ab jetzt werden die Typnamen automatisch in englisch, franzˆsisch
     oder deutsch ¸bersetzt}
      if (pos(temp, typ_list1) > 0) then typ_pos := pos(temp, typ_list1)
      else if (pos(temp, typ_list2) > 0) then typ_pos := pos(temp, typ_list2)
      else if (pos(temp, typ_list3) > 0) then typ_pos := pos(temp, typ_list3);
      temp := copy({$ifdef usa}typ_list2{$else}{$ifdef fra}typ_list3{$else}typ_list1{$endif}{$endif}, typ_pos, 10);

      typ[c] := trim(temp);
			if typ[c] = '' then typ[c] := {$ifdef usa}'Lines'{$else}{$ifdef fra}
          'Lignes'{$else}'Linien'{$endif}{$endif};


{Phan 02: Ab jetzt werden die Farbnamen automatisch in englisch, franzˆsisch
		 oder deutsch ¸bersetzt}
      temp := trim(COPY(line, 3 * entry + 1,entry));
      if (pos(temp, farb_list1) > 0) then farb_pos := pos(temp, farb_list1)
			else if (pos(temp, farb_list2) > 0) then farb_pos := pos(temp, farb_list2)
      else if (pos(temp, farb_list3) > 0) then farb_pos := pos(temp, farb_list3);
      temp := copy({$ifdef usa}farb_list2{$else}
        {$ifdef fra}farb_list3{$else}
        farb_list1{$endif}{$endif}, farb_pos, 9);

			wahlfarbe[c] := trim(temp);

      if wahlfarbe[c] = '' then wahlfarbe[c] := {$ifdef usa}'black'{$else}
          {$ifdef fra}'noir'{$else}'schwarz'{$endif}{$endif};
		end;
		closefile(Source);
  end;
end;

procedure grafen_Writedata;
var
	dest: textfile;
  line: shortstring;
  c: Integer;
begin
  assignfile(dest, graphdat_file);
  rewrite(dest);
  for c := 1 to pakgraf.max do
	begin
    if xachse[c] = '[ konstant ]' then line := ''
    else line := xachse[c];
    while length(line) < entry do line := line + ' ';
    if yachse[c] = '[ konstant ]' then line := line + ''
    else line := line + yachse[c];
    while length(line) < 2 * entry do line := line + ' ';
    if trim(line) <> '' then
    begin
      line := line + typ[c];
			while length(line) < 3 * entry do line := line + ' ';
      line := line + wahlfarbe[c];
			while length(line) < 4 * entry do line := line + ' ';
			writeln(dest, line);
		end;
  end;
	closefile(dest);
end;

begin
	screen.cursor := crhourglass;
	write_datfile(Self, Daten, sgGrenzen);

	assignfile(check, range_datfile);
	rename(check, range_sectempfile);
	reset(check);
	check_prgfile;
	assignfile(Source, range_datfile);
	assignfile(dest, range_tempfile);
	reset(Source);
	rewrite(dest);
	for c := 1 to 4 do
	begin
		readln(Source, line[1]);
    readln(check, line[1]);
    writeln(dest, line[1]);
  end;
  closefile(check);
	while not EOF(Source) do
  begin
    for c := 1 to 3 do readln(Source, line[c]);
    reset(check);
		for c := 1 to 4 do readln(check, line2[1]);
    line2[1] := '';
    while not EOF(check) and (COPY(line2[1], 1,entry) <> COPY(line[1], 1,entry)) do for c := 1 to 3 do readln(check, line2[c]);
    closefile(check);
    for c := 1 to 3 do
    begin
      if COPY(line2[c], 1,entry) = COPY(line[c], 1,entry) then line[c] := line2[c];
      writeln(dest, line[c]);
    end;
	end;
	closefile(Source);
	reset(check);
  for c := 1 to 4 do readln(check, line[1]);
  while not EOF(check) do
	begin
    for c := 1 to 3 do readln(check, line[c]);
    c := pos('=', line[1]);
    if c > 0 then for c := 1 to 3 do writeln(dest, line[c]);
  end;
  closefile(check);
  closefile(dest);

  datei_loeschen(range_sectempfile);{&SB120: ge‰ndert}

	datei_loeschen(range_datfile);{&SB120: neu}

	rename(dest, range_datfile);
  read_datfile(Self, Daten, sgGrenzen);
	grafen_readdata;
  for zaehler1 := 1 to max do
	begin
		exists := False;
		for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(xachse[zaehler1])) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
		if not exists then xachse[zaehler1] := '';
		exists := False;
		for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(yachse[zaehler1])) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
		if not exists then yachse[zaehler1] := '';
	end;
	grafen_writedata;
	for zaehler1 := 0 to pakmaform.ausgaben.Count - 1 do
	begin
		for zaehler2 := 0 to tgedit(pakmaform.ausgaben.items[zaehler1]).liste.Count - 1 do
		begin
			element := pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]);
			if element.typ < ed_ausgabe then
			begin
				if element.s_s.st.typ = absolut then
				begin
					exists := False;
					for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(element.s_s.st.xbez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
					if not exists then element.s_s.st.xbez := '[ konstant ]';
					exists := False;
					for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(element.s_s.st.ybez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
					if not exists then element.s_s.st.ybez := '[ konstant ]';
				end;
				case element.typ of
					ed_pfeil:
					begin
						exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(element.e_s.st.xbez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then
						begin
							element.e_s.st.xbez := '[ konstant ]=1';
							element.e_s.st.f_x := 0;
						end;
						exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(element.e_s.st.ybez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then
						begin
							element.e_s.st.ybez := '[ konstant ]=1';
							element.e_s.st.f_y := 0;
						end;
						exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(ppfeil(element).breite.Name)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then ppfeil(element).breite.Name := '[ konstant ]=1';
					end;
					ed_uhr:
					begin
						exists := False;
            for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(element.e_s.st.xbez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then element.e_s.st.xbez := '[ konstant ]=1';
            exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(element.e_s.st.ybez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then element.e_s.st.ybez := '[ konstant ]=1';
					end;
					ed_widerstandkette:
					begin
						if element.e_s.st.typ = absolut then
						begin
							exists := False;
							for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(element.e_s.st.xbez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
							if not exists then element.e_s.st.xbez := '[ konstant ]';
							exists := False;
							for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(element.e_s.st.ybez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
							if not exists then element.e_s.st.ybez := '[ konstant ]';
						end;
						exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(pwiderstandkette(element).w_anzahlbez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then pwiderstandkette(element).w_anzahlbez := '[ konstant ]';
					end;
					else
					begin
						if element.e_s.st.typ = absolut then
						begin
							exists := False;
							for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(element.e_s.st.xbez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
							if not exists then if element.typ = ed_vektor_reihe then element.e_s.st.xbez := '[ konstant ]=1' else element.e_s.st.xbez := '[ konstant ]';
							exists := False;
							for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(element.e_s.st.ybez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
							if not exists then if element.typ = ed_vektor_reihe then element.e_s.st.ybez := '[ konstant ]=1' else element.e_s.st.ybez := '[ konstant ]';
						end;
					end;
				end;
				if element.typ = ed_vektor_reihe then if pvektor_reihe(element).es_s.st.typ = absolut then
					begin
						exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(pvektor_reihe(element).es_s.st.xbez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then pvektor_reihe(element).es_s.st.xbez := '[ konstant ]';
						exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(pvektor_reihe(element).es_s.st.ybez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then pvektor_reihe(element).es_s.st.ybez := '[ konstant ]';
						exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(pvektor_reihe(element).element_anzahlbez)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then pvektor_reihe(element).element_anzahlbez := '[ konstant ]';
					end;
			end
			else
			begin
				case element.typ of
					ed_balken:
					begin
						exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(pbalken(element).eigen.variable)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then
						begin
							pbalken(element).eigen.variable := '';
							pbalken(element).aus_var.Name := '';
							pbalken(element).aus_var.nummer := varnum(pbalken(element).aus_var.Name);
						end;
					end;
					ed_grossanzeige:
					begin
						exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(pgrossanzeige(element).eigen.variable)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then
            begin
              pgrossanzeige(element).eigen.variable := '';
              pgrossanzeige(element).aus_var.Name := '';
              pgrossanzeige(element).aus_var.nummer := varnum(pgrossanzeige(element).aus_var.Name);
            end;
					end;
					ed_zeigerinstrument:
          begin
            exists := False;
						for zaehler3 := 1 to sggrenzen.rowcount - 1 do if gross(getonlyvarname(pzeiger(element).eigen.variable)) = gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists := True;
						if not exists then
            begin
              pzeiger(element).eigen.variable := '';
              pzeiger(element).aus_var.Name := '';
							pzeiger(element).aus_var.nummer := varnum(pzeiger(element).aus_var.Name);
						end;
          end;
				{ed_graph:
          begin
						for zaehler4:=1 to pakgraf.max do
						begin
              exists:=false;
							for zaehler3:=1 to sggrenzen.rowcount-1 do if gross(getonlyvarname(pgrafenfenster(element).graf_data[zaehler4].xbez))=gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists:=true;
							if not exists then
							begin
								pgrafenfenster(element).graf_data[zaehler4].xbez:='';
								pgrafenfenster(element).graf_data[zaehler4].xname:='';
							end;
							exists:=false;
							for zaehler3:=1 to sggrenzen.rowcount-1 do if gross(getonlyvarname(pgrafenfenster(element).graf_data[zaehler4].ybez))=gross(getonlyvarname(Daten.Variablen[zaehler3])) then exists:=true;
              if not exists then
              begin
                pgrafenfenster(element).graf_data[zaehler4].ybez:='';
								pgrafenfenster(element).graf_data[zaehler4].yname:='';
              end;
            end;
          end;}
				end;
      end;
    end;
    tgedit(pakmaform.ausgaben.items[zaehler1]).neu_zeichnen;
  end;
	screen.cursor := crdefault;
end;

procedure tbereichsgrenzen.scale_all;
var
	Source: textfile;
  anzvar, c: Integer;
  min, max: Real48;
  line: shortstring;
begin
  write_datfile(Self, Daten, sgGrenzen);

  if fileexists(valuefile) then
  begin
    assignfile(Source, range_datfile);
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			for c := 1 to 4 do readln(Source, line);
			anzvar := 0;
      while not EOF(Source) do
      begin
        INC(anzvar);
				for c := 1 to 3 do readln(Source, line);
			end;
      closefile(Source);
      for c := 1 to anzvar do
      begin
        getrange(c, anzvar, min, max);
        CheckGrenzen(min, max);
        save_Grenzen(c, min, max);

        disable_referenz(c);{&SB96: neu}
			end;
      read_datfile(Self, Daten, sgGrenzen);
    end;
  end 
  else messagedlg({$ifdef usa}'First the Core Program must be started once!'
      {$else}{$ifdef fra}'Le programme central doit Ítre lancÈ au moins une fois!'
      {$else}'Zun‰chst muﬂ das Kernprogramm mindestens einmal ausgef¸hrt werden!'{$endif}{$endif},
      mtInformation, [mbOK], 0);
end;

procedure tbereichsgrenzen.scale_single;
var
  v: file;
begin
	write_datfile(Self, Daten, sgGrenzen);

  assignfile(v, valuefile);
  {$I-} reset(v);{$I+}
	if ioresult = 0 then
  begin
    closefile(v);
		scale_var.showmodal;
    read_datfile(Self, Daten, sgGrenzen);
	end
  else messagedlg({$ifdef usa}'First the Core Program must be started once!'
			{$else}{$ifdef fra}'Le programme central doit Ítre lancÈ au moins une fois!'
			{$else}'Zun‰chst muﬂ das Kernprogramm mindestens einmal ausgef¸hrt werden!'{$endif}{$endif},
			mtInformation, [mbOK], 0);
end;

procedure tbereichsgrenzen.no_file(s: shortstring);
var
  str: array[0..100] of Char;
begin
  s := {$ifdef usa}'The File ' + s + ' cannot be opened!'{$else}{$ifdef fra}'Le Fichier ' + s + ' ne peut pas Ítre ouvert!'
    {$else}'Die Datei ' + s + ' kann nicht geˆffnet werden!'{$endif}{$endif};
  Messagedlg(s, mtError, [mbOK], 0);
end;

function tbereichsgrenzen.substitute_file(s: shortstring): Boolean;
var 
	str: array[0..100] of Char;
begin
	s := {$ifdef usa}'The File ' + s + ' allready exists! Overwrite?'{$else}{$ifdef fra}'Le Fichier ' + s + 'existe dÈj‡! Remplacer?'
		{$else}'Die Datei ' + s + ' existiert bereits! Soll Sie ersetzt werden?'{$endif}{$endif};
	substitute_file := Messagedlg(s, mtConfirmation, [mbYes, mbNo], 0) = idYes;
end;

procedure Tbereichsgrenzen.FormCloseQuery(Sender: TObject;
	var CanClose: Boolean);
var AltAendern_Gr, AltNicht_Paint: Boolean;
		pz: Longint;
begin
	if ModalResult = mrOK then FormDeactivate(Sender)
	else
	begin
		Datei_Kopieren(TD + '\bereich.alt', range_datfile);
		read_datfile(Self, Self.Daten, sgGrenzen);
		SetzeBereichsGrenzen(Self, Self.Daten, sgGrenzen);
	end;
	CanClose := True;
	ModalResult := mrIgnore;
	Datei_Loeschen(TD + '\bereich.alt');
end;

procedure Tbereichsgrenzen.FormDestroy(Sender: TObject);
var Zaehler: Integer;
begin
	for Zaehler := 1 to max_anz_reihen do cAutoSkalierung[Zaehler].Free;
end;

procedure Tbereichsgrenzen.cAutoSkalierungChanged(Sender: TObject);
var Zaehler: Integer;
begin
	if not NichtUpdate then
	begin
		Daten.AutoSkalierung[TAutoScaleCheckBox(Sender).Tag] := 128 * Integer(TAutoScaleCheckBox(Sender).Locked) + Integer(TAutoScaleCheckBox(Sender).AutoScale) + Integer(TAutoScaleCheckBox(Sender).Mode) * 256;
		if not TAutoScaleCheckBox(Sender).AutoScale then if copy(sgGrenzen.Cells[2, TAutoScaleCheckBox(Sender).Tag], 1, 2) = '//' then sgGrenzen.Cells[2, TAutoScaleCheckBox(Sender).Tag] := copy(sgGrenzen.Cells[2, TAutoScaleCheckBox(Sender).Tag], 3, length(sgGrenzen.Cells[2, TAutoScaleCheckBox(Sender).Tag]) - 2); 
		AutoSkaliere(TAutoScaleCheckBox(Sender).Tag, Daten, sgGrenzen);
		for Zaehler := 1 to sgGrenzen.RowCount - 1 do AutoSkaliere(Zaehler, Daten, sgGrenzen);
	end;
end;

procedure AutoSkaliere(n: Integer; var Daten: TBereichsgrenzenDaten; var sgGrenzen: TStringGrid);
var minVal, maxVal, tempMin, tempMax: real48;
		line2, minValS, maxValS: String;
		Zaehler: Integer;
begin
	with Daten do
	begin
		if AutoSkalierung[n] mod 128 = 0 then
		begin
			sgGrenzen.Cells[3, n] := ManuelleWerte[n].Links;
			sgGrenzen.Cells[4, n] := ManuelleWerte[n].Rechts;
		end
		else
		begin
			line2 := sgGrenzen.Cells[2, n];
			if (trim(line2) <> '') and (copy(line2, 1,2) <> '//') then sgGrenzen.Cells[2, n] := '//' + copy(line2, 1,entry - 2);
			if FileExists(ValueFile) then
			begin
				minVal := -1;
				maxVal := 1;
				getrange(n, sgGrenzen.RowCount - 1, minVal, maxVal);
				for Zaehler := 1 to sgGrenzen.RowCount - 1 do if gross(trim(sgGrenzen.Cells[2, Zaehler])) = gross(trim(Daten.Variablen[n])) then
				begin
					getrange(Zaehler, sgGrenzen.RowCount - 1, tempMin, tempMax);
					minVal := math.Min(minVal, tempMin);
					maxVal := Math.Max(maxVal, tempMax);
				end;
				CheckGrenzen(minVal, maxVal);
				case TAutoScaleMode(AutoSkalierung[n] div 256) of
					cbZero:
					begin
						if minVal > 0 then minVal := 0;
						if maxVal < 0 then maxVal := 0;
					end;
					cbPlusMinus:
					begin
						maxVal := Math.Max(Abs(minVal), Abs(maxVal));
						minVal := - maxVal;
					end;
				end;
				minValS := copy(Strr(minVal, 10), 1, entry);
				while ((pos('.', minValS) <> 0) and (minValS[length(minValS)] = '0')) do minValS := copy(minValS, 1, length(minValS) - 1);
				if minValS[length(minValS)] = '.' then minValS := copy(minValS, 1, length(minValS) - 1);
				sgGrenzen.Cells[3, n] := minValS;
				maxValS := copy(Strr(maxVal, 10), 1, entry);
				while ((pos('.', maxValS) <> 0) and (maxValS[length(maxValS)] = '0')) do maxValS := copy(maxValS, 1, length(maxValS) - 1);
				if maxValS[length(maxValS)] = '.' then maxValS := copy(maxValS, 1, length(maxValS) - 1);
				sgGrenzen.Cells[4, n] := maxValS;
			end;
		end;
	end;
end;

procedure Tbereichsgrenzen.sggrenzenTopLeftChanged(Sender: TObject);
var Zaehler: Integer;
begin
	if not NichtUpdate then for Zaehler := 1 to max_anz_reihen do
	begin
		cAutoSkalierung[Zaehler].Visible := (curr_max <> -1) and (Zaehler >= sgGrenzen.TopRow) and (Zaehler < sgGrenzen.TopRow + sgGrenzen.VisibleRowCount);//and (cAutoSkalierung[Zaehler].Top >= sgGrenzen.Top + sgGrenzen.DefaultRowHeight + 3) and (cAutoSkalierung[Zaehler].Top <= sgGrenzen.Top + 2 + (sgGrenzen.DefaultRowHeight + 1) * (sgGrenzen.VisibleRowCount + 1));
		if cAutoSkalierung[Zaehler].Visible then cAutoSkalierung[Zaehler].Top := sgGrenzen.Top + 2 + (sgGrenzen.DefaultRowHeight + 1) * (Zaehler - sgGrenzen.TopRow + 1) + (sgGrenzen.DefaultRowHeight - cAutoSkalierung[Zaehler].Height) div 2;
		Application.ProcessMessages;
	end;
end;

procedure Tbereichsgrenzen.sggrenzenKeyPress(Sender: TObject;
	var Key: Char);
var Zaehler: Integer;
begin
	if not NichtUpdate then
	begin
		with Daten do
		begin
			case sgGrenzen.Selection.Left of
				2:
				begin
					cAutoSkalierung[sgGrenzen.Selection.Top].AutoScale := False;
					AutoSkalierung[sgGrenzen.Selection.Top] := 128 * Integer(cAutoSkalierung[sgGrenzen.Selection.Top].Locked) + Integer(cAutoSkalierung[sgGrenzen.Selection.Top].AutoScale) + Integer(cAutoSkalierung[sgGrenzen.Selection.Top].Mode) * 256;
					for Zaehler := 1 to sgGrenzen.RowCount - 1 do AutoSkaliere(Zaehler, Daten, sgGrenzen);
				end;
				3, 4:
				begin
					if sgGrenzen.Selection.Left = 4 then sgGrenzen.Cells[3, sgGrenzen.Selection.Top] := ManuelleWerte[sgGrenzen.Selection.Top].Links;
					if sgGrenzen.Selection.Left = 3 then sgGrenzen.Cells[4, sgGrenzen.Selection.Top] := ManuelleWerte[sgGrenzen.Selection.Top].Rechts;
					cAutoSkalierung[sgGrenzen.Selection.Top].AutoScale := False;
					AutoSkalierung[sgGrenzen.Selection.Top] := 128 * Integer(cAutoSkalierung[sgGrenzen.Selection.Top].Locked) + Integer(cAutoSkalierung[sgGrenzen.Selection.Top].AutoScale) + Integer(cAutoSkalierung[sgGrenzen.Selection.Top].Mode) * 256;
				end;
			end;
		end;
	end;
end;

procedure Tbereichsgrenzen.sggrenzenSetEditText(Sender: TObject; ACol,
	ARow: Integer; const Value: String);
begin
	if not NichtUpdate then
	begin
		with Daten do
		begin
			if not (Autoskalierung[ARow] mod 128 = 1) and (ACol in [3, 4]) then
			begin
				ManuelleWerte[ARow].Links := sgGrenzen.Cells[3, ARow];
				ManuelleWerte[ARow].Rechts := sgGrenzen.Cells[4, ARow];
			end;
		end;
	end;
end;

procedure Tbereichsgrenzen.sggrenzenDrawCell(Sender: TObject; ACol,
	ARow: Integer; Rect: TRect; State: TGridDrawState);
begin
	if ACol = 1 then
	begin
		if ARow = 0 then
		begin
			sgGrenzen.Canvas.Brush.Color := $ff9090;
			sgGrenzen.Canvas.Pen.Width := 0;
			sgGrenzen.Canvas.Rectangle(rect.left, rect.top, rect.Right, rect.Bottom);
			sgGrenzen.Canvas.Font.Style := [fsBold];
			sgGrenzen.Canvas.TextOut(rect.left + 2, rect.top + 2, 'Autoskal.');
		end;
	end;
end;

procedure Tbereichsgrenzen.sggrenzenMouseDown(Sender: TObject;
	Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
var ACol, ARow, Zaehler: Integer;
begin
	sgGrenzen.MouseToCell(X, Y, ACol, ARow);
	if ACol = 1 then
	begin
		if (ARow = 0) and (Button = mbLeft) then
		begin
			AlleAutoSkalieren := 1 - AlleAutoSkalieren;
			for Zaehler := 1 to sgGrenzen.RowCount - 1 do
			begin
				if not ((Daten.AutoSkalierung[Zaehler] mod 256) div 128 = 1) and not ((sgGrenzen.Cells[2, Zaehler] <> '') and (copy(sgGrenzen.Cells[2, Zaehler], 1, 2) <> '//')) then
				begin
					cAutoSkalierung[Zaehler].AutoScale := Boolean(AlleAutoSkalieren);
					Daten.AutoSkalierung[Zaehler] := 128 * Integer(cAutoSkalierung[Zaehler].Locked) + Integer(cAutoSkalierung[Zaehler].AutoScale) + Integer(cAutoSkalierung[Zaehler].Mode) * 256;
				end;
			end;
			for Zaehler := 1 to sgGrenzen.RowCount - 1 do AutoSkaliere(Zaehler, Daten, sgGrenzen);			
		end;
	end;
end;

procedure Tbereichsgrenzen.FormResize(Sender: TObject);
begin
	bOK.Left := ClientWidth - 171;
	bAbbruch.Left := ClientWidth - 83;
	sgGrenzen.Width := ClientWidth - 16;
	sgGrenzen.Height := ClientHeight - 43;
	sgGrenzen.ColWidths[5] := sgGrenzen.ClientWidth - sgGrenzen.ColWidths[0] - sgGrenzen.ColWidths[1] - 3*sgGrenzen.ColWidths[2] - 6;
	sggrenzenTopLeftChanged(Self);
end;

procedure Tbereichsgrenzen.bOKClick(Sender: TObject);
begin
	ModalResult := mrOK;
	close;
end;

procedure Tbereichsgrenzen.bAbbruchClick(Sender: TObject);
begin
	close;
end;

function Check_DoppelteVariablen: Boolean;
var Liste, Variablen: TStringList;
		Zaehler, Zaehler2: Integer;
		Doppelt: Boolean;
		Variable, DoppelteVariablen: String;
begin
	Check_DoppelteVariablen := True;
	if not Pakmaform.Entwicklungsmodus or not FileExists(Range_DatFile) then exit;
	Liste := TStringList.Create;
	Variablen := TStringList.Create;
	Liste.LoadFromFile(range_datfile);
	for Zaehler := 1 to (Liste.Count - 4) div 3 do Variablen.Add(GetOnlyVarName(Copy(Liste.Strings[Zaehler*3+1], 1, Entry)));
	if Variablen.Count > 0 then
	begin
		Zaehler := 0;
		repeat
			Doppelt := False;
			Variable := Variablen.Strings[Zaehler];
			for Zaehler2 := Zaehler + 1 to Variablen.Count -1 do if Variable = Variablen.Strings[Zaehler2] then Doppelt := True;
			if Doppelt then
			begin
				Zaehler2 := Zaehler;
				repeat
					if Variable = Variablen.Strings[Zaehler2] then Variablen.Delete(Zaehler2) else Inc(Zaehler2);
				until Zaehler2 >= Variablen.Count;
				DoppelteVariablen := DoppelteVariablen + Variable + ', ';
			end
			else Inc(Zaehler);
		until Zaehler >= Variablen.Count;
		DoppelteVariablen := Copy(DoppelteVariablen, 1, Length(DoppelteVariablen)-2);
		if DoppelteVariablen <> '' then
		begin
			if MessageDlg('Das Projekt kann nicht gestartet werden, weil folgende Variablen in den Bereichsgrenzen doppelt auftreten: ' + DoppelteVariablen + '. Dieser Fehler kann beseitigt werden, indem nach dem Aufruf der Bereichsgrenzenliste (F7) der Men¸punkt "Bearbeiten -> Variablenliste bereinigen" gew‰hlt wird.', mtError, [mbIgnore, mbCancel], 0) = mrCancel then Check_DoppelteVariablen := False;
		end;
	end;
	Variablen.Free;
	Liste.Free;
end;

end.
