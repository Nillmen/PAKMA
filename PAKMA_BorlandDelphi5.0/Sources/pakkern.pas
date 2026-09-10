unit pakkern;

interface

function kern_starten(compile: Boolean): Boolean;

implementation

uses pakmain, classes, pakglob, msutils, pakobj, fpakrang, fpakedit, windows, sysutils, pakconst, fpakeig;

function kern_starten(compile: Boolean): Boolean;
const
  entry = 20;
  entry_vars = 40;
  max = 500;
  outmarker = {$ifdef usa}'output('{$else}{$ifdef fra}'sortie('{$else}'ausgabe('{$endif}{$endif};
  outmarker_d = 'ausgabe(';
  outmarker_e = 'output(';
	outmarker_f = 'sortie(';
var
	run_pkpfile,
	run_exefile,
	var_datfile,
	var_tempfile,
	range_datfile,
	range_wrkfile,
	compiler,
	valuefile: shortstring;
	var_to_varfile, FoundDT: Boolean;{&CK8}
	full_useline, tempstring: shortstring;{&CK28:neue Variable}
	kernprogrammliste, liste_pasfile, liste_usefile, liste_initfile, liste_arrayfile, liste_varfile, liste_startfile, templiste: TStringList;

	procedure InitConstants;
	var
		_str: array[0..255] of Char;
		i: Integer;
	begin{InitConst}
		{%PK Pakma.ini auf Pakma.ini umbenannt}

		{{graf.dat  kern.pas  t.err  temp.bak  mestmp  aus TMP-Dir nicht erw‰hnt}
		run_pkpfile := TD + '\temp.pwk ';{{bereinigtes Kernprogramm aus Editor}
		run_exefile := TD + '\kern.exe';
    var_datfile := TD + '\var.dat';{{Variablendatei, ggf. leer}
		var_tempfile := TD + '\var.tmp';{{in TMP-Dir nicht vorhanden}
		range_datfile := TD + '\temp.dat';{{f¸r Bereichsgrenzen}
    range_wrkfile := TD + '\temp.dwk';{{Standard f¸r Bereichsgrenzen}
    compiler := TD + '\tpcstart.bat';{{Compileraufruf mit Message-Umleitung}
    valuefile := TD + '\values';{{kein Textformat}
  end;{InitConst}
type
  varlisttype = array[1..max] of String;
var 
  Source{, dest, vardest, arraydest, initdest}: textfile;{&CK33a:ergÑnzt um initdest}
  line: String;
  {&CK1: 'Leiche' namens 'possition: integer;' in der Deklaration entfernt}
	varlist: varlisttype;
	arraysize: array[1..max] of Integer;
	methode,
  beginset,
	usewritten: Boolean;
  isproc, fehlernr: Integer;{&CK30a: Typ von isproc geÑndert}
  Akt_Funktionsname: String[40];{&CK36a:neue Zeile}
  procedure clear_list;
	var
    c: Integer;
  begin
    for c := 1 to max do varlist[c] := '';
  end;
  function trim(s: String): String;
  begin
    while (s[1] = ' ') and (length(s) > 0) do s := COPY(s, 2,length(s) - 1);
		while (s[length(s)] = ' ') and (length(s) > 0) do s := COPY(s, 1,length(s) - 1);
		trim := s;
  end;
  procedure add_var(Name: String; size: Integer);{&CK16a:erweitert um size}
	var
    c: Integer;
  begin
    c := 0;
    repeat 
      INC(c)
    until varlist[c] = '';
    varlist[c] := trim(Name);
    arraysize[c] := size;{&CK16b:neue Zeile}
	end;
	{&CK9: Prozedur del_var erheblich umgestaltet}
	procedure del_var(s: Integer; var Name: String);{Vorsicht: name jetzt call-by-reference-Variable}
	var
    c: Integer;
    vname: String;
  begin
		vname := trim(Name);
    if vname[length(vname)] in ['$', '%', '?'] then Delete(vname, length(vname), 1);
    for c := s to max do if (varlist[c] = vname) or (varlist[c] = vname + '$') or (varlist[c] = vname + '%') then varlist[c] := '-'
    else if (varlist[c] = vname + '?') then Name := '-';
  end;
{&CK2/4 Zeilen: Funktion is_auto rekonstruiert, die in der Dokumentation
		erw‰hnt ist, im Quelltext jedoch fehlte. is_auto wird zur Erkennung von
		Variablen benˆtigt, die durch externe Deklaration definiert werden.}
  function is_auto(Name: String): Boolean;
  begin
		is_auto := Name[length(Name)] = '?';
  end;
  function is_string(Name: String): Boolean;
	begin
    is_string := Name[length(Name)] = '$';
  end;
  function is_integer(Name: String): Boolean;
  begin
    is_integer := Name[length(Name)] = '%';
  end;
  function is_del(s: String): Boolean;
	begin
		is_del := s = '-';
  end;
	function is_empty(s: String): Boolean;
	begin
    is_empty := s = '';
	end;
	function is_real(s: String): Boolean;
  begin
    {&CK3: nachfolgende Zeile erweitert im Sinne von &CK2}
    is_real := (not is_integer(s)) and (not is_string(s)) and (not is_auto(s));
  end;
  function is_function(s: String): Boolean;
  begin
    is_function := pos('function ', s) > 0;
  end;
	function is_procedure(s: String): Boolean;
	begin
    is_procedure := pos('procedure ', s) > 0;
	end;
  function is_newblock(s: String): Boolean;
  begin
    is_newblock := is_function(s) or is_procedure(s);
  end;
  procedure check_double;
  var 
    c: Integer;
  begin
		for c := 1 to max do if (not is_empty(varlist[c])) and (not is_del(varlist[c])) then del_var(c + 1, varlist[c]);
	end;
{&CK4: Funktionsname von 'no_reals' bzw. 'no_integers' bzw. 'no_strings'
		in 'n_of_reals' bzw. 'n_of_integers' bzw. 'n_of_strings' ge‰ndert,
		da die urspr¸ngliche Version st‰ndig Miﬂverst‰ndnisse provoziert.
		Die ƒnderungsstellen in diesem Programmteil sind mit &CK4 gekennzeichnet.
		Hat keine Konsequenzen auf andere Programmteile.    }
	function n_of_reals{&CK4}: Integer;
  var 
    c, nr: Integer;
  begin
    nr := 0;
		for c := 1 to max do if (not is_empty(varlist[c])) and (not is_del(varlist[c])) and is_real(varlist[c]) then INC(nr);
		n_of_reals{&CK4} := nr;
  end;
	function n_of_strings{&CK4}: Integer;
  var 
    c, ns: Integer;
	begin
    ns := 0;
    for c := 1 to max do if (not is_empty(varlist[c])) and (not is_del(varlist[c])) and is_string(varlist[c]) then INC(ns);
		n_of_strings{&CK4} := ns;
  end;
  function n_of_integers{&CK4}: Integer;
  var 
    c, ns: Integer;
  begin
    ns := 0;
		for c := 1 to max do if (not is_empty(varlist[c])) and (not is_del(varlist[c])) and is_integer(varlist[c]) then INC(ns);
		n_of_integers{&CK4} := ns;
  end;
{&ck12a+b: Prozedur CHECK_FOR_ASSIGNMENT verbessert, so da· auch Variablen,
				die in derselben Zeile hintereinander zugewiesen werden, in die
				Variablenliste aufgenommen werden. 11c+d: weitere énderungen}
  procedure check_for_assignment(l: String);
  var 
		p, q: Integer;
    rest: String;{&CK12a...Anfang}
  begin
    rest := l;
    repeat
      p := pos(rest, ';');
      if p = 0 then p := length(rest);
      l := copy(rest, 1,p - 1);
      Delete(rest, 1,p);
      p := pos(':=', l);
      if p > 0 then
      begin{&CK12a...Ende}
        {&CK5:Die folgende Zeile ist notwendig, um Variablen korrekt zu deklarieren.}
        {     WHILE l[p-1] IN ['%','$','?'] DO DEC(p);}
        {&CK5a: Irrtum. Zeile wieder entfernt.}
				l := trim(COPY(l, 1, p - 1));
        if pos('[', l) = 0 then
        {CK12c: nur ausfÅhren, wenn keine Zuweisung an ein Array}
        begin{CK12c}
          p := length(l);
					while (l[p] in ['a'..'z', '0'..'9', '_', '$', '%', '?']) and (p > 0) do DEC(p);{&CK34: bessere Auswahl}
					p := p + 1;{&CK34: neue Zeile; gehîrt dazu}
					{           WHILE (l[p]<>' ') AND (p>0) DO DEC(p); {&CK34: bessere Auswahl}
					l := COPY(l, p, length(l) - p + 1);
					add_var(l, 1);{&CK12d}{&CK16c:ergÑnzt um ',1'}
				end;{CK12c}
      end;
    until rest = '';{CK12b}
	end;
  function convert_umlaute(l: String): String;
	var
    str: Boolean;
    c: Integer;
  begin
    str := False;
    c := 0;
    repeat
      c := c + 1;
      if not str then
			begin
        if l[c] in ['‰', 'ƒ', 'ˆ', '÷', '¸', '‹'] then insert('e', l, c + 1);
        case l[c] of
          '‰', 'ƒ': l[c] := 'a';
          'ˆ', '÷': l[c] := 'o';
          '¸', '‹': l[c] := 'u';
					'%', '$', '?': l[c] := ' ';{%CK5a: Neue Zeile, damit
				bei Variablen, die keine REALS sind, das Zeichen, das den
				Typ angibt, in der Pascal-Deklaration wegfÑllt.}
				end;
			end;
      if l[c] = #39 then str := not str;
		until c >= length(l);
    convert_umlaute := l;
  end;
{&CK11:  neue Funktion Expand_Arraydefinition, die DIM-Anweisungen im
				Comal-Syntax in die entsprechenden Pascal-Anweisungen Åbersetzt.}
{&CK17: diese Funktion noch einmal erheblich ergÑnzt, um jeweils die evtl.
				nîtige Feldgrî·e fÅr die öbergabe an PAKMA zu bestimmen}
	function expand_arraydefinition(l: String): String;
{z.B.  dim aa[30,2], bb%[5..15], cc$[30] of 5;
			 -> VAR aa:ARRAY[0..30,0..2] of real; bb:ARRAY[5..15] of INTEGER; cc:ARRAY[0..30] OF STRING[5];}
  var 
    neu: String;
    p, p2, s: Integer;
    e0, e1, err, elementzahl: Integer;
		Name, typ: String;
  begin
    p := pos('dim ', l);
		neu := copy(l, 1,7) + 'var ';
    Delete(l, 1,p + 2);
    repeat
			Delete(l, 1,1);
			p := pos('[', l) - 1;
      Name := trim(copy(l, 1,p));
      if l[p] = '%' then 
			begin
				typ := 'integer';
				l[p] := ' ';
        Name[length(Name)] := '?'
			end
      else if l[p] = '$' then 
      begin 
				typ := 'string';
        l[p] := ' ';
        Name[length(Name)] := '?'
      end
      else 
      begin 
				typ := 'real';
        Name := Name +'?'
			end;
      elementzahl := 1;
      neu := neu + copy(l, 1,p) + ': array [';
      Delete(l, 1,p + 1);
      repeat
        p := pos(']', l);
				p2 := pos(',', l);
        if (p2 = 0) or (p2 > p) then p2 := p;
        s := pos('..', l);
        if (s = 0) or (s > p2) then 
				begin
          neu := neu + '0..' + copy(l, 1,p2 - 1);
          e0 := 0;
          val(copy(l, 1,p2 - 1), e1, err);
				end
				else
        begin
					neu := neu + copy(l, 1,p2 - 1);
					val(copy(l, 1,s - 1), e0, err);
          val(copy(l, s + 2,p2 - s - 2), e1, err);
        end;
				if err <> 0 then elementzahl := 0;
        elementzahl := elementzahl * (e1 - e0 + 1);
        Delete(l, 1,p2);
				if p <> p2 then neu := neu + ',';
      until p = p2;{kein Komma mehr}
      neu := neu + '] of ' + typ;
      l := trim(l);
			if copy(l, 1,3) = 'of ' then
      begin
				p := pos(',', l);
        if p = 0 then p := pos(';', l);
        if p = 0 then p := length(l);
        neu := neu + '[' + copy(l, 4,p - 4) + ']';
        Delete(l, 1,p - 1);
			end;
      neu := neu + '; ';
      if typ <> 'real' then elementzahl := 1;
			add_var(Name, elementzahl);
    until l[1] <> ',';
    expand_arraydefinition := neu;
  end;
	function expand_typdefinition(l: String): String;{&CK33}
	var
    p: Integer;
	begin
    repeat
      p := pos(':=', l);
      if p > 0 then Delete(l, p, 1);
    until p = 0;
    expand_typdefinition := l;
  end;
{&CK18:Neue Funktion expand_vardefinition, die (analog expand_arraydefinition)
	 fÅr real-Arrays, die per VAR deklariert sind, die Variablenanzahl bestimmt}
	function expand_vardefinition(l: String): String;
    {z.B. VAR aa:ARRAY[0..30,0..2] of real; bb:ARRAY[5..15] of INTEGER; cc:ARRAY[0..30] OF STRING[5];}
  var 
    p, p2, s: Integer;
		e0, e1, err, elementzahl: Integer;
    namen: String;
	begin
		expand_vardefinition := l;{Die Funktion fÅhrt nur Seiteneffekte aus}
    l := trim(l);
    if copy(l, 8,4) <> 'var ' then exit;
		Delete(l, 1,11);
    repeat
      p := pos(':', l);
			namen := copy(l, 1,p - 1);
      l := trim(copy(l, p + 1,length(l)));
      elementzahl := 1;{&CK9*: drei Zeilen hîher!}
			if copy(l, 1,5) = 'array' then
			begin
        p := pos('[', l);
				Delete(l, 1,p);
        repeat
					p := pos(']', l);
          p2 := pos(',', l);
          if (p2 = 0) or (p2 > p) then p2 := p;
					s := pos('..', l);
          val(trim(copy(l, 1,s - 1)), e0, err);
          if err <> 0 then elementzahl := 0;
          val(trim(copy(l, s + 2,p2 - s - 2)), e1, err);
          if err <> 0 then elementzahl := 0;
          elementzahl := elementzahl * (e1 - e0 + 1);
          Delete(l, 1,p2);
        until p = p2;{kein Komma mehr}
        l := trim(l);
        if copy(l, 1,3) <> 'of ' then elementzahl := 0;
        l := trim(copy(l, 3,length(l)));
        if copy(l, 1,4) <> 'real' then elementzahl := 1;
				repeat
          p := pos(',', namen);
          if p > 0 then add_var(copy(namen, 1,p - 1) + '?', elementzahl);
          Delete(namen, 1,p);
        until p = 0;
      end;
      add_var(namen + '?', elementzahl);{&CK9*: eine Zeile tiefer!}
      p := pos(';', l);
			Delete(l, 1,p);
		until p = 0;
  end;
	function expand_headerdefinition(l: String): String;
	var
    l_: String;
		a, p, pd, s, c: Integer;{&CK33a: a, pd, kommaok ist neu}
		kommaok: Boolean;
  begin
		if is_newblock(l) then
    begin
      var_to_varfile := False;{&CK8}
			kommaok := True;
      p := pos('(', l);
      if p > 0 then repeat
          a := p;{&CK33b: neue Zeile}
          repeat 
            INC(p)
          until (l[p] in [',', ')']) or (p > length(l));

          pd := pos(':', copy(l, a, length(l) - a));{&CK33:neu}
          if (pd > 0) and (a + pd < p) then 
					begin
						kommaok := True;
            if l[p] = ',' then l[p] := ';'
          end;
          l_ := copy(l, p - 1,a + pd - p + 1);{&CK33:neu}
          if ((p < length(l)) and (pd = 0)){&CK32:anderer Vergleich, &CK33c} or ((pos('$', l_) > 0) or (pos('%', l_) > 0) or (pos(')', l_) > 0)) or
						(not kommaok and (a + pd > p)){ (a, b:integer, c, d%, e, f:boolean, g, h:real);{-  Zeilenende: nichts Ñndern -  falls gar kein ':' mehr kommt, immer einfÅgen -  ')' und ':' kommt erst danach (Funktionstyp): einfÅgen
 -  ',': bei %$ auf jeden Fall einfÅgen;				 bei spÑterem %$, das vor ':' kommt, einfÅgen				 bei NOT KommaOK einfÅgen, wenn ':' erst spÑter oder gar nicht kommt							 (KommaOK anfangs true, gelîscht durch $%, gesetzt durch :)  }
            then 
					begin
            s := p;
            repeat 
              DEC(s)
            until l[s] <> ' ';
            if l[s] = '$' then 
						begin
              insert(':string', l, p);
              p := p + 7;
              kommaok := False;
            end
            else if l[s] = '%' then 
            begin 
              insert(':integer', l, p);
              p := p + 8;
              kommaok := False;
            end
            else 
						begin
              insert(':real', l, p);
              p := p + 5;
						end;
            if l[p] = ',' then l[p] := ';'
          end;
				until p >= length(l);
			Akt_Funktionsname := '';{&CK36b:neue Zeile}
			if is_function(l) then
      begin
				s := pos('(', l);
        if s <= 1 then s := pos(';', l);{&CK10: neue Zeile analog p<=1...}
        repeat 
          DEC(s)
        until l[s] <> ' ';
        p := pos(')', l) + 1;
        if (l[p] = ':') or ((p <= 1) and (pos(':', l) > 0)){&CK38: neue Abfrage; THEN-Teil neu; ELSE-Teil alt} then inc(s){&CK38: neue Bedingung fÅr folgende 4 Zeilen}
				else
				begin
          if p <= 1 then p := pos(';', l);
          {&CK10} if l[s] = '$' then insert(':string', l, p)
            {&CK10} 
          else if l[s] = '%' then insert(':integer', l, p)
            {&CK10} 
          else if l[s] <> '?' then 
          begin 
            insert(':real', l, p);
						inc(s)
          end;
        end;
        p := pos('function ', l) + 9;
        Akt_Funktionsname := copy(l, p, s - p);{&CK36c:neue Zeile}
        add_var(Akt_Funktionsname + '?', 1);{&CK16d: ergÑnzt um ',1'}
				{&CK10: 2 neue Zeilen, durch die der Funktionsname NICHT als Variable deklariert wird}
      end;
		end;

    p := pos('return', l);{&CK36d: 7 neue Zeilen}
		if p > 0 then repeat
        if (l[p - 1] in ['}', ' ']) and (l[p + 6] in [' ', '(']) then l := copy(l, 1,p - 1) + Akt_Funktionsname + ':=' + copy(l, p + 6,length(line) - p - 4);
        a := pos('return', copy(l, p + 1,length(l) - p));
        p := p + a;
      until a = 0;

    expand_headerdefinition := convert_umlaute(l);
  end;
	function del_marker(l: String): String;
  var 
		str: Boolean;
		c: Integer;
  begin
		str := False;
    for c := 1 to length(l) do
    begin
      if (l[c] in ['$', '%', '?']) and (not str) then l[c] := ' ';
      if l[c] = #39 then str := not str;
    end;
    del_marker := l;
  end;
  function arrayanzahl(vname: String): String;
	var
    c: Integer;
    s: String;
	begin
		vname := trim(vname);
    if vname[length(vname)] in ['$', '%', '?'] then Delete(vname, length(vname), 1);
		vname := vname + '?';
    s := '     1';
    c := 0;
    repeat
      inc(c);
			if (varlist[c] = vname) then
			begin
				str(arraysize[c]: 6,s);
				arrayanzahl := s;
				c := max;
			end;
		until c = max;
		arrayanzahl := s;
	end;

	function CheckVariable(Variable: String): Boolean;
	var
		c: Integer;
	begin
		CheckVariable := False;
		Variable := Gross(Variable);
		{&CK6: In der folg. Zeile muﬂ n_of_integers ebenfalls ber¸cksichtigt werden}
		if n_of_reals + n_of_strings + n_of_integers{&CK4} > 0 then
		begin
			for c := 1 to max do if not (is_empty(varlist[c]) or is_del(varlist[c])) and is_real(varlist[c]) then
				if gross(convert_umlaute(varlist[c])) = Variable then
				begin
					CheckVariable := True;
					Exit;
				end;
			for c := 1 to max do if not (is_empty(varlist[c]) or is_del(varlist[c])) and is_integer(varlist[c]) then
				if gross(convert_umlaute(COPY(varlist[c], 1,length(varlist[c]) - 1))) = Variable then
				begin
					CheckVariable := True;
					Exit;
				end;
		end;
	end;

	{&CK8: in create_definition Åberall 'dest' durch 'vardest' ersetzt (=10x) }
	procedure create_definition;
	var
		c: Integer;
		First: Boolean;
	begin
		{&CK6: In der folg. Zeile muﬂ n_of_integers ebenfalls ber¸cksichtigt werden}
		if n_of_reals + n_of_strings + n_of_integers{&CK4} > 0 then
		begin
			liste_varfile.add('{P   0}var');
			First := True;
			for c := 1 to max do if not (is_empty(varlist[c]) or is_del(varlist[c])) and is_real(varlist[c]) then
				begin
					if not First then
					begin
						liste_varfile.add(tempstring + ',');
					end;
					First := False;
					tempstring := '{P   0}' + convert_umlaute(varlist[c]);
				end;
			if n_of_reals{&CK4} > 0 then liste_varfile.add(tempstring + ':real;');
			First := True;
			for c := 1 to max do if not (is_empty(varlist[c]) or is_del(varlist[c])) and is_string(varlist[c]) then
				begin
					if not First then
					begin
						liste_varfile.add(tempstring + ',');
					end;
					First := False;
					tempstring := '{P   0}' + convert_umlaute(COPY(varlist[c], 1,length(varlist[c]) - 1));
				end;
			if n_of_strings{&CK4} > 0 then liste_varfile.add(tempstring + ':string;');
			First := True;
			for c := 1 to max do if not (is_empty(varlist[c]) or is_del(varlist[c])) and is_integer(varlist[c]) then
				begin
					if not First then
					begin
						liste_varfile.add(tempstring + ',');
					end;
					First := False;
					tempstring := '{P   0}' + convert_umlaute(COPY(varlist[c], 1,length(varlist[c]) - 1));
				end;
			if n_of_integers{&CK4} > 0 then liste_varfile.add(tempstring + ':integer;');
		end;
	end;
	(********************* von Vu ge‰ndert ***************** *)
	procedure create_output(var f: TStringList{textfile}; l: String; language: Byte);
	var
		Source: textfile;
		line, cstr: String;
		p, s, e, c, bracketOpen: Integer;
		varname, varformel: String;
	begin
		f.add('{P   0}Kern_Erweiterung;');
		f.add('{P   0}Nachrichten_auswerten (Taste);');
		case language of {VU 01}
			1: l := ',' + trim(COPY(l, pos(outmarker_e, l) + length(outmarker_e), length(l)));
			2: l := ',' + trim(COPY(l, pos(outmarker_d, l) + length(outmarker_d), length(l)));
			3: l := ',' + trim(COPY(l, pos(outmarker_f, l) + length(outmarker_f), length(l)));
		end;
		l := COPY(l, 1,length(l) - 2) + ',';
		l := convert_umlaute(l);
		for c := 1 to length(l) do if l[c] = ' ' then Delete(l, c, 1);
		p := 1;
		BracketOpen := 0;
		while p < Length(l) do
		begin
			if (l[p] = '[') and (BracketOpen = 0) then BracketOpen := p;
			if (l[p] = ']') and (BracketOpen > 0) then
			begin
				Delete(l, BracketOpen, p - BracketOpen + 1);
				p := BracketOpen;
				BracketOpen := 0;
			end
			else Inc(p);
		end;
		assignfile(Source, range_wrkfile);
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			liste_arrayfile.Clear;
			readln(Source, line);
			c := 0;
			while not EOF(Source) do
			begin
				INC(c);
				str(c: 1,cstr);
				readln(Source, line);
				varname := trim(COPY(line, 1, entry));
				varformel := trim(COPY(line, 8*entry+1,formelentry));
				p := pos('%', varname);
				if p > 0 then Delete(varname, p, 1);
				if pos('=', varname) > 0 then
				begin
					f.add('{R   0}ausg_wert:=' + copy(varname, pos('=', varname) + 1,length(varname)) + varformel + ';');
					varname := 'ausg_wert';
				end
				else if pos(',' + varname + ',', l) = 0 then
				begin
					f.add('{R   0}ausg_wert:=0;');
					varname := 'ausg_wert';
				end;
				if length(cstr) = 1 then cstr := cstr + ' ';
				f.add('{P   0}zuweisung(ausgabe.f' + cstr + ',' + varname + ', sizeof(ausgabe.f' + cstr + '), sizeof(' + varname + '));');
				liste_arrayfile.add('f' + cstr + ': array[1..' + arrayanzahl(varname) + '] of real;');
			end;
			f.add('{$ifdef dt}if not VideoIntervallGesetzt__ then VideoIntervall__ := dt;{$endif}');
			f.add('{P   0}uebergeben;');
			f.add('{P   0}sendmessage(pakma_hwindow, wm_pakma_getdata, 0, 0);');
			f.add('{P   0}IF pgm_ablauf=pl_exit THEN Exit;');
			closefile(Source);
		end;
	end;

	function parsestringparameters(functionstring: String): Integer;
	var
		zaehler, zaehler2, stringanzahl, zeilennr: Longint;
		functionpos, hochkommapos, parameterpos, klammerzupos: Byte;
		letzterparameter, zeile, zeilennrstring, textnachfunktion: String;
		instring: Boolean;
	begin
		zaehler := 0;
		parsestringparameters := -1;
		while zaehler < kernprogrammliste.Count do
		begin
			zeile := kernprogrammliste.strings[zaehler];
			zeilennrstring := copy(zeile, 1,7);
			if trim(zeile)[3] = 'X' then zeilennr := 1000+vali(trim(copy(zeile, 4, 3))) else
			if trim(zeile)[3] = 'I' then zeilennr := 2000+vali(trim(copy(zeile, 4, 3))) else
			zeilennr := vali(trim(copy(zeile, 3,4)));
			zeile := del_comment(zeile);
			functionpos := pos(gross(functionstring), gross(zeile));
			if zeile[functionpos + length(functionstring)] = '_' then functionpos := 0;
			if functionpos <> 0 then
			begin
				kernprogrammliste.Delete(zaehler);
				stringanzahl := 0;
				kernprogrammliste.insert(zaehler, zeilennrstring + copy(zeile, 1,functionpos - 1));
				kernprogrammliste.insert(zaehler + 1,zeilennrstring + 'begin');
				Delete(zeile, 1,functionpos + length(functionstring) - 1);
				zaehler2 := 0;
				instring := False;
				repeat
					inc(zaehler2);
					if (zeile[zaehler2]) = '''' then instring := not instring;
				until (zaehler2 > length(zeile)) or ((zeile[zaehler2] = ')') and not instring);
				if zaehler2 > length(zeile) then
				begin
					parsestringparameters := zeilennr;
					exit;
				end;
				klammerzupos := zaehler2;
				repeat
					dec(zaehler2);
				until (zaehler2 = 0) or (zeile[zaehler2] = ',');
				if zaehler2 = 0 then
				begin
					parsestringparameters := zeilennr;
					exit;
				end;
				letzterparameter := copy(zeile, zaehler2 + 1,klammerzupos - 1 - zaehler2);
				textnachfunktion := copy(zeile, klammerzupos + 1,length(zeile) - klammerzupos);
				Delete(zeile, klammerzupos + 1,length(zeile) - klammerzupos);
				parameterpos := pos('(', zeile);
				repeat
					Delete(zeile, 1,parameterpos);
					hochkommapos := pos('''', zeile);
					if hochkommapos <> 0 then
					begin
						parameterpos := pos(',', zeile);
						hochkommapos := pos('''', copy(zeile, hochkommapos + 1,length(zeile) - hochkommapos));
						if (parameterpos = 0) or (hochkommapos = 0) then
						begin
							parsestringparameters := zeilennr;
							exit;
						end
						else
						begin
							inc(stringanzahl);
							kernprogrammliste.Insert(zaehler + 2,zeilennrstring + functionstring + '_(' + copy(zeile, 1,parameterpos - 1) + ',' + letzterparameter + ');');
						end;
					end;
				until hochkommapos = 0;
				if stringanzahl = 0 then
				begin
					parsestringparameters := zeilennr;
					exit;
				end
				else
				begin
					kernprogrammliste.insert(zaehler + stringanzahl + 2,zeilennrstring + 'end');
					kernprogrammliste.insert(zaehler + stringanzahl + 3,zeilennrstring + textnachfunktion);
					inc(stringanzahl, 3);
				end;
			end
			else stringanzahl := 1;
			zaehler := zaehler + stringanzahl;
		end;
	end;

(*	function ReplaceFunction(OldFunction, NewFunction: String): Integer;
	var
		zaehler, zaehler2, stringanzahl, zeilennr: Longint;
		functionpos, hochkommapos, parameterpos, klammerzupos: Byte;
		letzterparameter, zeile, zeilennrstring, oldZeile, parameters: String;
		instring: Boolean;
	begin
		zaehler := 0;
		ReplaceFunction := -1;
		while zaehler < kernprogrammliste.Count do
		begin
			zeile := kernprogrammliste.strings[zaehler];
			zeilennrstring := copy(zeile, 1,7);
			if trim(zeile)[3] = 'X' then zeilennr := 1000+vali(trim(copy(zeile, 4, 3))) else
			if trim(zeile)[3] = 'I' then zeilennr := 2000+vali(trim(copy(zeile, 4, 3))) else
			zeilennr := vali(trim(copy(zeile, 3,4)));
			zeile := del_comment(zeile);
			functionpos := pos(gross(OldFunction), gross(zeile));
			if zeile[functionpos + length(OldFunction)] = '_' then functionpos := 0;
			stringanzahl := 0;
			if functionpos <> 0 then
			begin
				oldZeile := copy(zeile, 1,functionpos - 1);
				parameters := copy(zeile, functionpos + length(OldFunction), length(zeile));
				Delete(zeile, 1,functionpos + length(OldFunction) - 1);
				zaehler2 := 0;
				instring := False;
				repeat
					inc(zaehler2);
					if (zeile[zaehler2]) = '''' then instring := not instring;

				until (zaehler2 > length(zeile)) or ((zeile[zaehler2] = ')') and not instring);
				if zaehler2 > length(zeile) then
				begin
					ReplaceFunction := zeilennr;
					exit;
				end;
				klammerzupos := zaehler2;
				repeat
					dec(zaehler2);
				until (zaehler2 = 0) or (zeile[zaehler2] = ',');
				if zaehler2 = 0 then
				begin
					ReplaceFunction := zeilennr;
					exit;
				end;
				letzterparameter := copy(zeile, zaehler2 + 1,klammerzupos - 1 - zaehler2);
				textnachfunktion := copy(zeile, klammerzupos + 1,length(zeile) - klammerzupos);
				Delete(zeile, klammerzupos + 1,length(zeile) - klammerzupos);
				parameterpos := pos('(', zeile);
				repeat
					Delete(zeile, 1,parameterpos);
					parameterpos := pos(',', zeile);
					if (parameterpos <> 0) then inc(stringanzahl);
				until parameterpos = 0;
				if stringanzahl = OldParamCount then
				begin
				kernprogrammliste.Delete(zaehler);
				kernprogrammliste.insert(zaehler, zeilennrstring +  + NewFunction + '_' + parameters);
				end;
				stringanzahl := 0;
			end
			else stringanzahl := 1;
			zaehler := zaehler + stringanzahl;
		end;
	end;*)

	procedure del_exefile;
	begin
		datei_loeschen(run_exefile);{&SB117: ge‰ndert}
	end;
{  PROCEDURE call_tpc;
	var _str : array[0..255] of char;
	BEGIN
		strpcopy(_str,compiler);
		WinExec(_str, sw_hide);
	END;}
	{Vorhergehende Funktion wurde durch die Leipziger ge‰ndert:}
	{&&: Ziel: bessere Schnittstelle zum Aufruf des TPCW-Compilers.}
	procedure call_tpc;
	var
		_str: array[0..255] of Char;
		Msg: TMsg;
    ExecRes: Integer;
  begin
		strpcopy(_str, compiler);
    ExecRes := WinExec(_str, sw_hide);
    if ExecRes > 32 then
		begin
      //			if read_errorfile then
			begin
				kern_starten := True;
        //				compiliert:=id_start_repro;
			end;
(*			else
			begin
				kern_starten:=false;
				compiliert:=id_nicht_compiliert;
			end;*)
			//      WHILE GetModuleUsage(ExecRes) > 0 DO
      begin
        if PeekMessage(Msg, 0,0,0,pm_remove) then 
				begin
					DispatchMessage(Msg);
        end;
			end;
    end
    else
		begin
      kern_starten := False;
			compiliert := id_nicht_compiliert;
		end;
  end;
  function contains_kern: Boolean;
	var
    l: String;
		r: Boolean;
  begin
		reset(Source);
		r := False;
		while (not EOF(Source)) and (not r) do
		begin
			readln(Source, l);
			r := (pos('procedure kern;', l) > 0) or (pos('procedure core;', l) > 0);{&VU f¸r englische Version - V.Phan}
    end;
		contains_kern := r;
    reset(Source);
  end;
  procedure WriteUses(Zeile: String);{&CK28: Einige énderungen}
  var 
    datei: textfile;
    useline: String;
  begin{WriteUses}
    if not usewritten then full_useline := 'uses WinTypes, WinProcs, WObjects, ppakmes, strings ';{&CK24:zusÑtzlich Strings einbinden}
    if Zeile <> ';' then
		begin
			if zeile[length(zeile)] = ';' then zeile := copy(zeile, 1,length(zeile) - 1);
      if pos('use ', zeile) <> 0 then full_useline := full_useline + ',' + copy(zeile, pos('use ', zeile) + 4,length(zeile) - pos('use ', zeile) - 3)
			else full_useline := full_useline + ',' + copy(zeile, pos('uses ', zeile) + 5,length(zeile) - pos('uses ', zeile) - 4)
    end
    else 
    begin
			liste_usefile.add(full_useline + ';');
    end;
	end;{WriteUses}
  procedure Compile_startfile;
	var
		Source{, dest}, tmp: textfile;
    line, wert: String;
		t, varnr: Integer;{&CK-:2.Variable}
		function klein(a: String): String;
    var 
      c: Integer;
		begin
			for c := 1 to length(a) do if a[c] in ['A'..'Z'] then a[c] := chr(Ord(a[c]) + 32);
			klein := a;
    end;
	begin
    assignfile(Source, var_datfile);
    {$I-} reset(Source);{$I+}
    if ioresult = 0 then
    begin
			assignfile(tmp, var_tempfile);
      rewrite(tmp);
			liste_startfile.add('{P   0} PROCEDURE Nullwerte; BEGIN');{&CK31a:3 neue Zeilen}
			liste_startfile.add('{P   0} fillchar (begin_of_locals, ofs(end_of_locals) -ofs(begin_of_locals) ,0);');
      liste_startfile.add('{P   0} fillchar (begin_of_globals,ofs(end_of_globals)-ofs(begin_of_globals),0);');{&CK33}
      liste_startfile.add('{P   0} END; {$IFNDEF VER15}Neue Compilerversion?!{$ENDIF}');
			liste_startfile.add('{P   0} PROCEDURE Startwerte;');
			liste_startfile.add('const entry_vars=' + stri(entry_vars) + ';');
			liste_startfile.add('var source:text;');
			liste_startfile.add('FUNCTION trim(s: string): string; begin');
			liste_startfile.add('WHILE (s[1]='' '') AND (length(s)>0) DO s:=COPY(s,2,length(s)-1);');
			liste_startfile.add('WHILE (s[length(s)]='' '') AND (length(s)>0) DO s:=COPY(s,1,length(s)-1);');
			liste_startfile.add('trim:=s; end;');
			liste_startfile.add('function lese_startwert:real;');
			liste_startfile.add('var line:string; t,code:integer; ergebnis:real; begin');
			liste_startfile.add('repeat');
			liste_startfile.add('if not eof(source) then readln(source,line);');
			liste_startfile.add('until (trim(line)<>'''') or eof(source);');
			liste_startfile.add('for t:=1 to entry_vars do if line[t] in [''%'',''$'',''?''] then line[t]:='' '';');
(*			inc (varnr);
			str (varnr:4, wert);
			tempstring:='{V'+wert+'} '+COPY(line, 1, entry_vars)+' := ';*)
			liste_startfile.add('t:=4; REPEAT');
			(*			IF trim(Wert)<>'' THEN tempstring:=tempstring+wert+';';*)
			liste_startfile.add('val(trim(COPY(line, t*entry_vars+1, entry_vars)),ergebnis,code); t:=t-1;');
			liste_startfile.add('UNTIL (code=0) OR (t=1);');
      liste_startfile.add('lese_startwert:=ergebnis;');
			liste_startfile.add('end;');

      liste_startfile.add('begin');
			liste_startfile.add('if startwerte_einlesen=0 then begin');
      varnr := 0;{&CK-:neue Zeile}
			while not EOF(Source) do
			begin
        readln(Source, line);
				if trim(line) <> '' then
        begin
          if pos('[', copy(line, 1, entry_vars)) = 0 then {&CK27: neue Zeile}
						add_var(klein(convert_umlaute(trim(COPY(line, 1, entry_vars)))), 1);{&CK16e:ergÑnzt um ',1'}
          Write(tmp, COPY(line, 1, 3 * entry_vars));
					for t := 1 to entry_vars do if line[t] in ['%', '$', '?'] then line[t] := ' ';{&CK26}
					inc(varnr);{&CK-:3 neue Zeilen}
					str(varnr: 4, wert);
					tempstring := '{V' + wert + '} ' + COPY(line, 1, entry_vars) + ' := ';
          t := 4;
          repeat
            Wert := COPY(line, t * entry_vars + 1, entry_vars);
						if trim(Wert) <> '' then
						begin
              Write(tmp, Wert);
              tempstring := tempstring + wert + ';';
              liste_startfile.Add(tempstring);
            end;
						t := t - 1;
          until (trim(Wert) <> '') or (t = 1);
          if t = 1 then writeln(tmp, COPY(line, 4 * entry_vars + 1, entry_vars));
					writeln(tmp, COPY(line, 4 * entry_vars + 1, entry_vars));
        end;
      end;
			liste_startfile.add('end else begin');
      liste_startfile.add('assign(source,td+''\var.dat'');');
      liste_startfile.add('reset(source);');

			reset(Source);
      varnr := 0;{&CK-:neue Zeile}
      while not EOF(Source) do
			begin
        readln(Source, line);
				if trim(line) <> '' then
				begin
					for t := 1 to entry_vars do if line[t] in ['%', '$', '?'] then line[t] := ' ';{&CK26}
					inc(varnr);{&CK-:3 neue Zeilen}
					str(varnr: 4, wert);
          liste_startfile.Add('{V' + wert + '} ' + COPY(line, 1, entry_vars) + ' :=lese_startwert;');
        end;
			end;

      liste_startfile.add('close(source);');
			liste_startfile.add('end;');
      liste_startfile.add('END;');
			closefile(Source);

      datei_loeschen(var_datfile);{&SB117: ge‰ndert}

      closefile(tmp);
      rename(tmp, var_datfile);
    end;
  end;
  procedure check_startfile;
  var 
    f: textfile;
  begin
    if liste_startfile.Count = 0 then
		begin
			liste_startfile.add('PROCEDURE Nullwerte; BEGIN');{&CK31e:3 neue Zeilen}
			liste_startfile.add('fillchar (begin_of_locals, ofs(end_of_locals) -ofs(begin_of_locals) ,0);');
			liste_startfile.add('fillchar (begin_of_globals,ofs(end_of_globals)-ofs(begin_of_globals),0);');{&CK33}
			liste_startfile.add('END; {$IFNDEF VER15}Neue Compilerversion?!{$ENDIF}');
			liste_startfile.add('PROCEDURE Startwerte; BEGIN END;');
		end;
	end;
var
	line2: String;
begin
	with pakmaform do
	begin
		setcurrentdir(pd);
		kern_starten := True;
		if fileexists(td + '\t.err') then datei_loeschen(td + '\t.err');
		Methode := False;
		InitConstants;
		kernprogrammliste := TStringList.Create;
		liste_pasfile := TStringList.Create;
		liste_usefile := TStringList.Create;
		liste_initfile := TStringList.Create;
		liste_arrayfile := TStringList.Create;
		liste_varfile := TStringList.Create;
		liste_startfile := TStringList.Create;

		assignfile(Source, run_pkpfile);
		{$i-}
		reset(Source);
		{$i+}
		if ioresult <> 0 then rewrite(Source);
		liste_initfile.add('{P   0}var begin_of_globals:boolean;');
		isproc := Ord(contains_kern);{&CK30b:Typumwandlung}
		usewritten := False;
		clear_list;
		Compile_startfile;{&CK10}
		check_startfile;{&CK10}
		while not EOF(Source) do
		begin
			readln(Source, line);
			line := COPY(line, 8,length(line));
			if (copy(line, 1,5) <> 'type ') and (copy(line, 1,6) <> 'const ') then {&CK37:neu}
				check_for_assignment(line);
		end;
		{ check_double;                 {&CK10 Aufruf erfolgt spÑter}
		reset(Source);

		if isproc = 0 then
		{&CK30c: Abfrage fÅr Int statt Bool}
		begin
			liste_pasfile.add('{P   0}begin');
			liste_pasfile.add('{P   0}nullwerte;');{&CK31c:neue Zeile}
			liste_pasfile.add('{P   0}startwerte;');{&&:... der Variablen gemÑ· F6-Fenster}
			liste_pasfile.add('{P   0}kern_initialisierung;');{&&:... der Variablen gemÑ· F6-Fenster}
		end;

		templiste := liste_pasfile;

		reset(Source);
		var_to_varfile := False;
		while not EOF(Source) do
		begin
			readln(Source, line);
			if (COPY(line, 8,4) = 'var ') and var_to_varfile then expand_vardefinition(line)
			else if (COPY(line, 8,4) = 'dim ') and var_to_varfile then expand_arraydefinition(line)
			else if (pos('procedure kern_initialisierung;', line) > 0) then {&VU f¸r englische Version - V.Phan}
				var_to_varfile := True;
		end;

		reset(Source);
		var_to_varfile := True;{&CK8}
		while not EOF(Source) do

		begin
			readln(Source, line);
			if (pos(outmarker_e, line) > 0) or (pos(outmarker_d, line) > 0) or (pos(outmarker_f, line) > 0) then
			begin
				if (pos(outmarker_e, line) > 0) then create_output(templiste, line, 1)
				else
				begin
					if (pos(outmarker_d, line) > 0) then create_output(templiste, line, 2)
					else create_output(templiste, line, 3)
				end
			end
			else if (pos('use ', line) <> 0) or (pos('uses ', line) <> 0) then
			{&CK28}
			begin
				WriteUses(line);
				UseWritten := True;
			end
			{&CK8}
			else if (pos('var ', line) <> 0) and var_to_varfile then {&CK8}
				liste_initfile.add(expand_vardefinition(line))
			else if (pos('type ', line) <> 0) and var_to_varfile then {&CK33}
				liste_initfile.add(expand_typdefinition(line))
			else if (pos('const ', line) <> 0) and var_to_varfile then {&CK33}
				liste_initfile.add(expand_typdefinition(line))
			else if (pos('dim ', line) <> 0) and var_to_varfile then {&CK8}
				liste_initfile.add(expand_arraydefinition(line))
			else if (pos('procedure kern;', line) <> 0) or (pos('procedure core;', line) <> 0) then {&VU f¸r englische Version - V.Phan}
				var_to_varfile := True{&CK21d:neu}

			else if (pos('procedure ', line) <> 0) or (pos('function ', line) <> 0) then
			{&CK35}
			begin
				if isproc = -2 then
				begin
					templiste := liste_startfile;
					isproc := 1;
				end
				else if isproc = -1 then isproc := 1;
				templiste.add(convert_umlaute(del_marker(expand_headerdefinition(line))));
				if (pos('procedure kern_initialisierung;', line) <> 0) then var_to_varfile := True;
			end
	{        -1: innere Prozedur->startwerte weglassen;Reihenfolge lassen
					 -2: Reihenfolge Ñndern}

			else if line{copy(line,8,length(line)-7)} <> ';' then
			begin{&CK8}{&CK39:Bedingung neu}
				templiste.add(convert_umlaute(del_marker(expand_headerdefinition(line))));
			end;{&CK8}

			if (pos('procedure kern;', line) <> 0) or (pos('procedure core;', line) <> 0){&VU f¸r englische Version - V.Phan} then isproc := -1;{&CK30d:6 neue Zeilen}
			if isproc = -1 then if pos('begin', line) <> 0 then
				begin
					templiste.add('{P   0}nullwerte;');
					templiste.add('{P   0}startwerte;');
					templiste.add('{P   0}kern_initialisierung;');
					isproc := -2;
				end;
	{   IF pos('procedure kern;', line)>0 THEN    {&CK21e:entfernt
				BEGIN
					writeln(dest, '{R   0  $I kernvars.inc ');
					writeln(dest, '{R   0  $I kernstaw.inc ');
				END;}
		end;
		if isproc = 0 then templiste.add('{P   0}end;');
		check_double;{&CK10}

		liste_varfile.add('{P   0}var end_of_locals:boolean;');
		create_definition;
		liste_varfile.add('{P   0}var begin_of_locals:boolean;');

		closefile(Source);
		{VervollstÑndige und schreibe uses-Teil:}

		if compile then
		begin
			FoundDT := CheckVariable('dt');
			WriteUses(';');{&CK28:Aufrufbedingung entfernt}
			{Schreibe Init-Zeile je nach dem, ob Original, Reproduktion oder Modell vorliegt:}

			liste_initfile.add('{P   0}var end_of_globals:boolean;');{&CK33:neue Zeile}
			liste_initfile.add('type pstring=^string;');
			liste_initfile.add('tausgabefenster=record');
			liste_initfile.add('titel:string; elemente_anzahl:integer; elemente:array[0..255] of pstring; end;');
			liste_initfile.add('pausgabefenster=^tausgabefenster;');
			liste_initfile.add('var Reprotyp:byte;');{&CK25:neue Zeile}
			liste_initfile.add('Reprofaktor, VideoIntervall__:real;');{&CK25:neue Zeile}
			liste_initfile.add('startwerte_einlesen:byte;');
			liste_initfile.add('Pakma_HWindow:longint;');{&CK40a:neue Zeile}
			liste_initfile.add('ausgabefenster__:array[0..255] of pausgabefenster;');
			liste_initfile.add('ausgabefenster_anzahl__:integer;');
			liste_initfile.add('TD,PD:string;');
			liste_initfile.add('VideoIntervallGesetzt__:Boolean;');
			//    liste_initfile.add('  Delta__ : LongInt;');

			liste_initfile.add('function rgb(rot,gruen,blau:byte):longint;');
			liste_initfile.add('begin; rgb:=blau*65536+gruen*256+rot; end;');

			liste_initfile.add('function UpperCase__(S: string): string;');
			liste_initfile.add('var zaehler:byte; ergebnis:string; begin');
			liste_initfile.add('ergebnis:=s; for zaehler:=1 to length(s) do if (s[zaehler]>=''a'') and (s[zaehler]<=''z'') then');
			liste_initfile.add('ergebnis[zaehler]:=chr(ord(s[zaehler])-32); uppercase__:=ergebnis; end;');

			liste_initfile.add('function max__(a,b:real):real;');
			liste_initfile.add('begin; if a>b then max__:=a else max__:=b; end;');

			liste_initfile.add('function min__(a,b:real):real;');
			liste_initfile.add('begin; if a<b then min__:=a else min__:=b; end;');

			liste_initfile.add('{$S-,R-,I-,V-,B-}');

	(*    liste_initfile.add('  Function Cardinal__(L : LongInt) : Real;');
			liste_initfile.add('  begin                      {Cardinal}');
			liste_initfile.add('    if L < 0 then');
			liste_initfile.add('      Cardinal__ := 4294967296.0+L');
			liste_initfile.add('    else');
			liste_initfile.add('      Cardinal__ := L;');
			liste_initfile.add('  end;                       {Cardinal}');*)

			liste_initfile.add('  Function ElapsedTime__(Start, Stop : LongInt) : real;');
			liste_initfile.add('  begin                      {ElapsedTime}');
			liste_initfile.add('    ElapsedTime__ := 1000.0*(Stop-Start)/TimerResolution__;');
			liste_initfile.add('  end;                       {ElapsedTime}');

			liste_initfile.add('  Procedure InitializeTimer__;');
			liste_initfile.add('  begin                      {InitializeTimer}');
			liste_initfile.add('    Port[$43] := $34;        {00110100b}');
			liste_initfile.add('    Inline($EB/$00);         {jmp short $+2 ;Delay}');
			liste_initfile.add('    Port[$40] := $00;        {LSB = 0}');
			liste_initfile.add('    Inline($EB/$00);         {jmp short $+2 ;Delay}');
			liste_initfile.add('    Port[$40] := $00;        {MSB = 0}');
			liste_initfile.add('  end;                       {InitializeTimer}');

			liste_initfile.add('  Procedure RestoreTimer__;');
			liste_initfile.add('  begin                      {RestoreTimer}');
			liste_initfile.add('    Port[$43] := $36;        {00110110b}');
			liste_initfile.add('    Inline($EB/$00);         {jmp short $+2 ;Delay}');
			liste_initfile.add('    Port[$40] := $00;        {LSB = 0}');
			liste_initfile.add('    Inline($EB/$00);         {jmp short $+2 ;Delay}');
			liste_initfile.add('    Port[$40] := $00;        {MSB = 0}');
			liste_initfile.add('  end;                       {RestoreTimer}');

			liste_initfile.add('  Function ReadTimer__ : LongInt;');
			liste_initfile.add('  begin                      {ReadTimer}');
			liste_initfile.add('    Inline(');
			liste_initfile.add('      $FA/                   {cli             ;Disable interrupts}');
			liste_initfile.add('      $BA/$20/$00/           {mov  dx,$20     ;Address PIC ocw3}');
			liste_initfile.add('      $B0/$0A/               {mov  al,$0A     ;Ask to read irr}');
			liste_initfile.add('      $EE/                   {out  dx,al}');
			liste_initfile.add('      $B0/$00/               {mov  al,$00     ;Latch timer 0}');
			liste_initfile.add('      $E6/$43/               {out  $43,al}');
			liste_initfile.add('      $EC/                   {in   al,dx      ;Read irr}');
			liste_initfile.add('      $89/$C7/               {mov  di,ax      ;Save it in DI}');
			liste_initfile.add('      $E4/$40/               {in   al,$40     ;Counter --> bx}');
			liste_initfile.add('      $88/$C3/               {mov  bl,al      ;LSB in BL}');
			liste_initfile.add('      $E4/$40/               {in   al,$40}');
			liste_initfile.add('      $88/$C7/               {mov  bh,al      ;MSB in BH}');
			liste_initfile.add('      $F7/$D3/               {not  bx         ;Need ascending counter}');
			liste_initfile.add('      $E4/$21/               {in   al,$21     ;Read PIC imr}');
			liste_initfile.add('      $89/$C6/               {mov  si,ax      ;Save it in SI}');
			liste_initfile.add('      $B0/$FF/               {mov  al,$0FF    ;Mask all interrupts}');
			liste_initfile.add('      $E6/$21/               {out  $21,al}');
			liste_initfile.add('      $B8/$40/$00/           {mov  ax,$40     ;read low Word of time}');
			liste_initfile.add('      $8E/$C0/               {mov  es,ax      ;from BIOS data area}');
			liste_initfile.add('      $26/$8B/$16/$6C/$00/   {mov  dx,es:[$6C]}');
			liste_initfile.add('      $89/$F0/               {mov  ax,si      ;Restore imr from SI}');
			liste_initfile.add('      $E6/$21/               {out  $21,al}');
			liste_initfile.add('      $FB/                   {sti             ;Enable interrupts}');
			liste_initfile.add('      $89/$F8/               {mov  ax,di      ;Retrieve old irr}');
			liste_initfile.add('      $A8/$01/               {test al,$01     ;Counter hit 0?}');
			liste_initfile.add('      $74/$07/               {jz   done       ;Jump if not}');
			liste_initfile.add('      $81/$FB/$FF/$00/       {cmp  bx,$FF     ;Counter > $FF?}');
			liste_initfile.add('      $77/$01/               {ja   done       ;Done if so}');
			liste_initfile.add('      $42/                   {inc  dx         ;else count int req.}');
			liste_initfile.add('      {done:}');
			liste_initfile.add('      $89/$5E/$FC/           {mov [bp-4],bx   ;set Function result}');
			liste_initfile.add('      $89/$56/$FE);          {mov [bp-2],dx}');
			liste_initfile.add('  end;                       {ReadTimer}');

	(*    liste_initfile.add('  Procedure Calibrate__;');
			liste_initfile.add('  Const');
			liste_initfile.add('    Reps = 1000;');
			liste_initfile.add('  Var');
			liste_initfile.add('    I : Word;');
			liste_initfile.add('    L1, L2, Diff : LongInt;');
			liste_initfile.add('  begin                      {Calibrate}');
			liste_initfile.add('    Delta__ := MaxInt;');
			liste_initfile.add('    For I := 1 to Reps do begin');
			liste_initfile.add('      L1 := ReadTimer__;');
			liste_initfile.add('      L2 := ReadTimer__;');
			liste_initfile.add('      Diff := L2-L1;');
			liste_initfile.add('      if Diff < Delta__ then');
			liste_initfile.add('        Delta__ := Diff;');
			liste_initfile.add('    end;');
			liste_initfile.add('  end;                       {Calibrate}');*)

			liste_initfile.add('{$S+,R+,I+}');

			liste_initfile.add('function getdirfromfile(ndatei:string):string;');
			liste_initfile.add('var pz:byte;');
			liste_initfile.add('begin');
			liste_initfile.add('	pz:=length(ndatei);');
			liste_initfile.add('	repeat');
			liste_initfile.add('		dec(pz);');
			liste_initfile.add('	until (pz=0) or (ndatei[pz]=''\'');');
			liste_initfile.add('	getdirfromfile:=copy(ndatei,1,pz-1);');
			liste_initfile.add('end;');

			liste_initfile.add('PROCEDURE TKern.KernStarten(Var Msg : Tmessage);');
			liste_initfile.add('BEGIN {KernStarten}');
			liste_initfile.add('{P   0}  init_mes(Reprofaktor, Reprotyp);');{&CK25:Zeile geÑndert}
			liste_initfile.add('TKern_kern;');
			liste_initfile.add('postmessage(Pakma_HWindow, wm_pakma_endmess, 0, 0);');{&CK40b:neue Zeile}
			liste_initfile.add('END;  {KernStarten}');

			liste_initfile.add('procedure tkern.seriell(ComPort: Byte; DeviceAlias: String);');
			liste_initfile.add('begin; end;');

			liste_initfile.add('procedure tkern.init_seriell(ComPort: Byte);');
			liste_initfile.add('begin; postmessage(Pakma_HWindow, wm_pakma_initcomdevice, comport, 0); end;');

			liste_initfile.add('function tkern.mes_w_seriell(ComPort: Byte):real;');
			liste_initfile.add('begin; sendmessage(Pakma_HWindow, wm_pakma_getcomvalue, comport, 0);');
			liste_initfile.add('mes_w_seriell:=getcomvalue_value; end;');

			liste_initfile.add('procedure tkern.getcomvalue_receive(var msg:tmessage);');
			liste_initfile.add('type tvalue=record case integer of 0:(wparam:longint;lparam:longint); 1:(rparam:real); end;');
			liste_initfile.add('var value:tvalue;');
			liste_initfile.add('begin; value.wparam:=msg.wparam; value.lparam:=msg.lparam; getcomvalue_value:=value.rparam; end;');

			liste_initfile.add('procedure tkern.vorb_seriell(ComPort: byte; Ablage: Real);');
			liste_initfile.add('begin; sendmessage(pakma_hwindow,wm_kern_vorb_seriell,comport,Trunc(ablage)); end;');

	(*	 liste_initfile.add('function mitt(n:longint):real;');
			liste_initfile.add('var zaehler:longint; summe:real; begin; summe:=0; for zaehler:=1 to n do begin; u_meter; summe:=summe+mes_w; end;');
			liste_initfile.add('if n=0 then mitt:=0 else mitt:=summe/n; end;');*)

			liste_initfile.add('procedure tkern.maus_seriell(ComPort: Byte);');
			liste_initfile.add('begin; MessTyp__ := mmSeriellMaus__; seriellmaus_comport__ := Trunc(Max__(1,Min__(4,ComPort)));');
			liste_initfile.add('SendMessage(Pakma_HWindow, wm_pakma_initseriellmaus, ComPort, 0); end;');

			liste_initfile.add('procedure tkern.mes_p_maus(comport: Byte; Achse: Real);');
			liste_initfile.add('begin; sendmessage(Pakma_HWindow, wm_pakma_getseriellmausvalue, comport, 0);');
			liste_initfile.add('MessWarten__ := mmSeriellMaus__;');
			liste_initfile.add('if reprotyp = 2 then schleifenzeit_zeit__ := SeriellMaus_Intervall__');
			liste_initfile.add('else schleifenzeit_warten__ := false; end;');

			liste_initfile.add('procedure tkern.mes_maus(comport: Byte);');
			liste_initfile.add('begin; mes_p_maus(comport, 2); end;');

			liste_initfile.add('function tkern.mes_wp_maus(ComPort: Byte; Achse: Real):Real;');
			liste_initfile.add('begin; ComPort := Trunc(Max__(1,Min__(4,ComPort)));');
			liste_initfile.add('if Achse = 2 then mes_wp_maus:=getseriellmaus_value[ComPort].Y');
			liste_initfile.add('else mes_wp_maus:=getseriellmaus_value[ComPort].X; end;');

			liste_initfile.add('function tkern.mes_w_maus(ComPort: Byte):Real;');
			liste_initfile.add('begin mes_w_maus := mes_wp_maus(ComPort, 1); end;');

			liste_initfile.add('procedure tkern.vorb_maus(ComPort: Byte; Ablage: Real);');
			liste_initfile.add('begin; sendmessage(pakma_hwindow,wm_kern_vorb_seriellmaus,comport,Trunc(ablage)); end;');

			liste_initfile.add('procedure tkern.getseriellmausvalue_receive(var msg:tmessage);');
			liste_initfile.add('begin; getseriellmaus_value[seriellmaus_comport__].X:=Integer(msg.wparam);');
			liste_initfile.add('getseriellmaus_value[seriellmaus_comport__].Y:=-Integer(msg.lparam);end;');

			liste_initfile.add('procedure tkern.cassy_s;');
			liste_initfile.add('begin; MessTyp__ := mmCassy__; BoxTyp__ := mmCassy__;');
			liste_initfile.add('SendMessage(Pakma_HWindow, wm_pakma_initcassy, 0, 0); end;');

			liste_initfile.add('function tkern.mes_p_cassy(Kanal:Real):Real;');
			liste_initfile.add('begin; sendmessage(Pakma_HWindow, wm_pakma_setcassyvalue, 0, trunc(Kanal));');
			liste_initfile.add('MessWarten__ := mmCassy__;');
			liste_initfile.add('if MessModus__ <> mess_modus_f then schleifenzeit_zeit__ := Cassy_Intervall__ else');
			liste_initfile.add('schleifenzeit_warten__ := false; end;');

			liste_initfile.add('function tkern.mes_wp_cassy(kanal: Real):Real;');
			liste_initfile.add('begin; sendmessage(Pakma_HWindow, wm_pakma_getcassyvalue, 0, trunc(kanal));');
			liste_initfile.add('mes_wp_cassy:=getcassyvalue_value;end;');

			liste_initfile.add('procedure tkern.vorb_cassy(Ablage: Real);');
			liste_initfile.add('begin; sendmessage(pakma_hwindow,wm_kern_vorb_cassy,0,Trunc(ablage)); end;');

			liste_initfile.add('procedure tkern.m_bereich_cassy(v: real; kanal: real);');
			liste_initfile.add('var vInt: Integer;');
			liste_initfile.add('begin; if v = 100 then v := U100V; if v = 30 then v := U30V; if v = 10 then v := U10V; if v = 3 then v := U3V;');
			liste_initfile.add('if v = 1 then v := U1V; if (v = 0.1) or (v = 0.01) then v := U300mV; vInt := trunc(v);');
			liste_initfile.add('if not (vInt in [U100V, U30V, U10V, U3V, U1V, U300mV, I3A, I1A, I300mA, I100mA]) then vInt := cassy_s_error;');
			liste_initfile.add('sendmessage(pakma_hwindow,wm_pakma_cassy_m_bereich, vInt, trunc(kanal)); end;');

			liste_initfile.add('procedure tkern.zaehlen_cassy;');
			liste_initfile.add('begin; sendmessage(pakma_hwindow,wm_pakma_cassy_m_bereich, cassy_s_zaehlen, 0); end;');

			liste_initfile.add('procedure tkern.vor_rueck_cassy;');
			liste_initfile.add('begin; sendmessage(pakma_hwindow,wm_pakma_cassy_m_bereich, cassy_s_vor_rueck, 0); end;');

			liste_initfile.add('procedure tkern.u_meter_cassy;');
			liste_initfile.add('begin; sendmessage(pakma_hwindow,wm_pakma_cassy_m_bereich, cassy_s_u_meter, 0); end;');

			liste_initfile.add('procedure tkern.getcassyvalue_receive(var msg:tmessage);');
			liste_initfile.add('type tvalue=record case integer of 0:(wparam:longint;lparam:longint); 1:(rparam:real); end;');
			liste_initfile.add('var value:tvalue;');
			liste_initfile.add('begin; value.wparam:=msg.wparam; value.lparam:=msg.lparam; getcassyvalue_value:=value.rparam;end;');

			liste_initfile.add('procedure tkern.repro_cassy(reproduktion: boolean);');
			liste_initfile.add('begin; repro__ := reproduktion; sendmessage(pakma_hwindow,wm_pakma_setreprocassy, 0, integer(reproduktion)); end;');

			liste_initfile.add('procedure tkern.anzahl_mes_cassy(anzahl: real);');
			liste_initfile.add('begin; sendmessage(pakma_hwindow,wm_pakma_setanzahlmessungencassy, 0, trunc(anzahl)); end;');

			liste_initfile.add('procedure tkern.trigger_cassy(value: real; direction: String);');
			liste_initfile.add('var dir: Integer;');
			liste_initfile.add('begin; dir := trigger_off; if direction = ''+'' then dir := trigger_rising;');
			liste_initfile.add('if direction = ''-'' then dir := trigger_falling; {if direction = ''+-'' then dir := trigger_both;}');
			liste_initfile.add('sendmessage(pakma_hwindow,wm_pakma_setTriggerCassy, dir, round(value * 1000)); end;');

			liste_initfile.add('procedure tkern.s_folg_cassy(s: String; dt: real);');
			liste_initfile.add('begin; MessModus__ := mess_modus_i; if s = ''f'' then MessModus__ := mess_modus_f;');
			liste_initfile.add('SendMessage(Pakma_HWindow, wm_pakma_setcassyinterval, MessModus__, Round(dt * 100000));');
			liste_initfile.add('Cassy_Intervall__ := dt * 1000;end;');

			liste_initfile.add('procedure tkern.import(filename:string);');
			liste_initfile.add('begin; end;');

			liste_initfile.add('function tkern.mes_wp_import(spalte: Byte):real;');
			liste_initfile.add('begin; mes_wp_import := mes_w_import(spalte); end;');

			liste_initfile.add('function tkern.mes_w_import(spalte: Byte):real;');
			liste_initfile.add('begin; sendmessage(Pakma_HWindow, wm_pakma_getimportvalue, spalte, 0);');
			liste_initfile.add('mes_w_import:=getimportvalue_value; end;');

			liste_initfile.add('procedure tkern.getimportvalue_receive(var msg:tmessage);');
			liste_initfile.add('type tvalue=record case integer of 0:(wparam:longint;lparam:longint); 1:(rparam:real); end;');
			liste_initfile.add('var value:tvalue;');
			liste_initfile.add('begin; value.wparam:=msg.wparam; value.lparam:=msg.lparam; getimportvalue_value:=value.rparam;end;');

			liste_initfile.add('procedure tkern.vorb_import(ablage: Real);');
			liste_initfile.add('begin; sendmessage(pakma_hwindow,wm_kern_vorb_import,0,Trunc(ablage)); end;');

			liste_initfile.add('procedure tkern.neue_zeile_import;');
			liste_initfile.add('begin; sendmessage(pakma_hwindow,wm_kern_neue_zeile_import,0,0); end;');

			liste_initfile.add('procedure tkern.mes_p_import;');
			liste_initfile.add('begin; sendmessage(pakma_hwindow,wm_kern_neue_zeile_import,0,1); end;');

			liste_initfile.add('var start__variable__:real;');
			liste_initfile.add('var start__blinken__:boolean;');
			liste_initfile.add('var ablauf_an_variable__:real;');

			liste_initfile.add('function start__:real;');
			liste_initfile.add('begin');
			liste_initfile.add('if start__blinken__ and (start__variable__=0) then begin; ablauf_an_variable__:=0;');
			liste_initfile.add('postmessage(pakma_hwindow, wm_pakma_ablaufbutton_blinken,1,0);');
			liste_initfile.add('start__blinken__:=false;end;');
			liste_initfile.add('if start__variable__=1 then begin;start__blinken__:=true; postmessage(pakma_hwindow, wm_pakma_ablaufbutton_blinken,0,0);end;');
			liste_initfile.add('start__:=start__variable__;');
			liste_initfile.add('start__variable__:=0;');
			liste_initfile.add('yield;');
			liste_initfile.add('end;');

			liste_initfile.add('function ablauf_start:real; begin; ablauf_start:=start__; end;');

			liste_initfile.add('function ablauf_an:real; begin; ablauf_an:=ablauf_an_variable__;');
			liste_initfile.add('if (ablauf_an_variable__=0) and start__blinken__ then postmessage(pakma_hwindow, wm_pakma_ablaufbutton_blinken,1,0);');
			liste_initfile.add('start__blinken__:=false; end;');

			liste_initfile.add('procedure tkern.ablauf_ruecksetzen;');
			liste_initfile.add('begin; ablauf_an_variable__:=0; start__variable__:=0; postmessage(pakma_hwindow, wm_pakma_ablaufbutton_blinken,1,0); end;');

			liste_initfile.add('procedure tkern.ablauf_zeigen;');
			liste_initfile.add('begin; ablauf_an_variable__:=0; start__variable__:=0; postmessage(pakma_hwindow, wm_pakma_ablaufbutton_blinken,1,1); end;');

			liste_initfile.add('function getausgabefensterindex__(ausgabefenster:string):longint;');
			liste_initfile.add('var zaehler:integer; begin');
			liste_initfile.add('getausgabefensterindex__:=-1; zaehler:=0; while zaehler<ausgabefenster_anzahl__ do begin;');
			liste_initfile.add('if ausgabefenster__[zaehler]^.titel=uppercase__(ausgabefenster) then begin; getausgabefensterindex__:=zaehler;');
			liste_initfile.add('exit; end; inc(zaehler); end; end;');

			liste_initfile.add('function getelementindex__(element:string):longint;');
			liste_initfile.add('var zaehler1,zaehler2:integer; begin');
			liste_initfile.add('getelementindex__:=-1; zaehler1:=0; while zaehler1<ausgabefenster_anzahl__ do begin;');
			liste_initfile.add('zaehler2:=0; while zaehler2<ausgabefenster__[zaehler1]^.elemente_anzahl do begin;');
			liste_initfile.add('if ausgabefenster__[zaehler1]^.elemente[zaehler2]^=uppercase__(element) then begin');
			liste_initfile.add('getelementindex__:=zaehler1*256+zaehler2; exit; end; inc(zaehler2); end; inc(zaehler1); end; end;');

			liste_initfile.add('procedure element_linienfarbe_(element:string;farbe:real);');
			liste_initfile.add('var index:integer; begin');
			liste_initfile.add('index:=getelementindex__(element); if index<> -1 then sendmessage(pakma_hwindow,wm_pakma_setzelinienfarbe,index,round(farbe))');
			liste_initfile.add('else messagebeep(0);	end;');

			liste_initfile.add('procedure element_fuellfarbe_(element:string;farbe:real);');
			liste_initfile.add('var index:integer; begin');
			liste_initfile.add('index:=getelementindex__(element); if index<> -1 then sendmessage(pakma_hwindow,wm_pakma_setzefuellfarbe,index,round(farbe))');
			liste_initfile.add('else messagebeep(0);	end;');

			liste_initfile.add('procedure element_sichtbar_(element:string;sichtbar:real);');
			liste_initfile.add('var index:integer; begin');
			liste_initfile.add('index:=getelementindex__(element); if index<> -1 then sendmessage(pakma_hwindow,wm_pakma_setzesichtbar,index,round(sichtbar))');
			liste_initfile.add('else messagebeep(0);	end;');

			liste_initfile.add('procedure graf_loeschen(element:string);');
			liste_initfile.add('var index:integer; begin');
			liste_initfile.add('index:=getelementindex__(element); if index<> -1 then sendmessage(pakma_hwindow,wm_pakma_cleargraf_einen,index,0)');
			liste_initfile.add('else messagebeep(0);	end;');

	//		liste_initfile.add('procedure autoskalieren; begin; sendmessage(pakma_hwindow,wm_pakma_autoskalieren,0,0); end;');

			liste_initfile.add('function ArcCos(X: real): real;begin;x:=max__(-1,min__(x,1));arccos := ArcTan2__(Sqrt(1 - X*X), X);end;');
			liste_initfile.add('function ArcSin(X: real): real;begin;x:=max__(-1,min__(x,1));arcsin := ArcTan2__(X, Sqrt(1 - X*X));end;');
			liste_initfile.add('function ArcCosinus(X: real): real;begin;arccosinus:=arccos(x)*180/pi;end;');
			liste_initfile.add('function ArcSinus(X: real): real;begin;arcsinus:=arcsin(x)*180/pi;end;');
			liste_initfile.add('function sinus(x:real):real;begin;sinus:=sin(x*pi/180);end;');
			liste_initfile.add('function cosinus(x:real):real;begin;cosinus:=cos(x*pi/180);end;');
			liste_initfile.add('function tan(x:real):real;begin;tan:=sin(x)/cos(x);end;');
			liste_initfile.add('function tangens(x:real):real;begin;tangens:=tan(x*pi/180);end;');
			liste_initfile.add('function arctangens(x:real):real;begin;arctangens:=arctan(x)*180/pi;end;');

			liste_initfile.add('procedure maussichtbar; begin; sendmessage(pakma_hwindow,wm_pakma_maussichtbar,1,0); ppakmes.maussichtbar; end;');
			liste_initfile.add('procedure mausunsichtbar; begin; sendmessage(pakma_hwindow,wm_pakma_maussichtbar,0,0); ppakmes.mausunsichtbar; end;');
			liste_initfile.add('procedure mausort; begin; sendmessage(pakma_hwindow,wm_pakma_maussichtbar,0,0); ppakmes.mausort; end;');
			liste_initfile.add('procedure mauszaehlen; begin; sendmessage(pakma_hwindow,wm_pakma_maussichtbar,0,0); ppakmes.mauszaehlen; end;');

			liste_initfile.add('procedure tkern.taste_gedrueckt(var msg:tmessage);');
			liste_initfile.add('begin taste:=chr(msg.wparam); end;');

			liste_initfile.add('procedure tkern.schleifenzeit(zeit:real);');
			liste_initfile.add('begin; schleifenzeit_zeit__:=max__(0.001,zeit)*1000;');
			liste_initfile.add('if schleifenzeit_warten__ and (reprotyp <> 1) then begin; schleifenzeit_warten__ := False;');
			liste_initfile.add('repeat; yield; until elapsedtime__(schleifenzeit_timer__,readtimer__)>=schleifenzeit_zeit__*reprofaktor; end;');
			liste_initfile.add('schleifenzeit_timer__:=readtimer__; end;');

			liste_initfile.add('procedure tkern.Video_Frame_(element:string;nr:real);');
			liste_initfile.add('var index:integer; begin');
			liste_initfile.add('index:=getelementindex__(element); if index<> -1 then sendmessage(pakma_hwindow,wm_pakma_setzevideoframe,index,round(nr))');
			liste_initfile.add('else messagebeep(0);	end;');

			liste_initfile.add('procedure tkern.Video_Intervall(zeit:real);');
			liste_initfile.add('begin; VideoIntervall__ := max__(0, zeit); VideoIntervallGesetzt__ := True; end;');

			//ab hier Kern-Erweiterungen

			liste_initfile.add('const wm_pakma_stempeln = wm_user+214;');
			liste_initfile.add('const stempeln_aus = 0;');
			liste_initfile.add('const stempeln_ein = 1;');
			liste_initfile.add('const stempeln_neu = 2;');
			liste_initfile.add('procedure Stempeln(Value: Byte);');
			liste_initfile.add('begin');
			liste_initfile.add('  PostMessage(Pakma_HWindow, wm_pakma_stempeln, Value, 0);');
			liste_initfile.add('end;');
			liste_initfile.add('PROCEDURE tkern.startknopf(Var Msg:Tmessage);');
			liste_initfile.add('BEGIN');
			liste_initfile.add('start__variable__:=msg.wparam;');
			liste_initfile.add('ablauf_an_variable__:=msg.wparam;');
			liste_initfile.add('end;');

			{Lˆsche alte exe-Datei}
			del_exefile;

			if FoundDt then kernprogrammliste.add('{$define dt}');
			if PakmaEinstellungenForm.rGenaueExceptions.Checked then kernprogrammliste.add('program Kernprogramm;')
			else kernprogrammliste.add('{$n+}program Kernprogramm;');
			kernprogrammliste.AddStrings(liste_usefile);
			kernprogrammliste.add('var taste :Char;');
			kernprogrammliste.add('    Zeit,LetzteZeit,LetzteMausZeit:Longint;');
			kernprogrammliste.add('    mmsg:tmsg;');

			kernprogrammliste.add('type pgm_lauf_modus=(pl_stop, pl_einzel, pl_lauf, pl_exit);');

			kernprogrammliste.add('type');
			kernprogrammliste.add('  PVariable = ^TVariable;');
			kernprogrammliste.add('  TVariable = record');
			kernprogrammliste.AddStrings(liste_arrayfile);
			kernprogrammliste.add('              end;');

			kernprogrammliste.add('const Pgm_Kopfzeile : ARRAY[0..2,Boolean] OF PCHAR = (');
			kernprogrammliste.add('		 (''PAKMA-Kern [Original] unterbrochen''    ,''PAKMA-Kern als Original''    ),');
			kernprogrammliste.add('     (''PAKMA-Kern [Modell] unterbrochen''      ,''PAKMA-Kern als Modell''      ),');
			kernprogrammliste.add('     (''PAKMA-Kern [Reproduktion] unterbrochen'',''PAKMA-Kern als Reproduktion''));');
			kernprogrammliste.add('  TimerResolution__ = 1193181.667;');

			kernprogrammliste.add('{R   0}const wm_pakma_getdata   = wm_user + 0;');
			kernprogrammliste.add('{R   0}      wm_pakma_startmess = wm_user + 004;');
			kernprogrammliste.add('{R   0}      wm_pakma_endmess   = wm_user + 005;');
			kernprogrammliste.add('						 wm_pakma_cleargraf = wm_user + 006;');
			kernprogrammliste.add('             wm_pakma_neugraf   = wm_user + 008;        {&CKn}');
			kernprogrammliste.add('             wm_pakma_rschieber = wm_user + 007;        {&CKs}');
			kernprogrammliste.add('             wm_pakma_gschieber = wm_user + 208;        {&CKs}');
			kernprogrammliste.add('       			 wm_pakma_taste = wm_user + 213;');

			kernprogrammliste.add('             wm_kernpause		  = wm_user + 209;');
			kernprogrammliste.add('			       wm_kerneinzelschritt= wm_user + 210;');
			kernprogrammliste.add('				     wm_kerngeschwindigkeit=wm_user + 211;');

			kernprogrammliste.add('             wm_terminateKern   = wm_user + 203;');
			kernprogrammliste.add('             wm_fastterminateKern=wm_user + 207;');
			kernprogrammliste.add('             wm_pause           = wm_user + 204;');
			kernprogrammliste.add('             wm_KernStarten     = wm_user + 205;');

			// ab hier neue Message-Werte

			kernprogrammliste.add('wm_kern_startknopf=wm_user+215;');
			kernprogrammliste.add('wm_pakma_initcomdevice=wm_user+216;');
			kernprogrammliste.add('wm_pakma_getcomvalue=wm_user+217;');
			kernprogrammliste.add('wm_kern_getcomvalue_receive=wm_user+218;');
			kernprogrammliste.add('wm_pakma_setzelinienfarbe = wm_user + 219;');
			kernprogrammliste.add('wm_pakma_cleargraf_einen = wm_user + 220;');
			kernprogrammliste.add('wm_kern_taste_gedrueckt = wm_user + 221;');
			kernprogrammliste.add('wm_kern_vorb_seriell = wm_user + 222;');
			kernprogrammliste.add('wm_pakma_ablaufbutton_blinken = wm_user + 223;');
			kernprogrammliste.add('wm_pakma_getimportvalue=wm_user+224;');
			kernprogrammliste.add('wm_kern_getimportvalue_receive=wm_user+225;');
			kernprogrammliste.add('wm_kern_vorb_import = wm_user + 226;');
			kernprogrammliste.add('wm_kern_neue_zeile_import = wm_user + 227;');
			kernprogrammliste.add('wm_pakma_setzesichtbar = wm_user + 228;');
			kernprogrammliste.add('wm_pakma_setzefuellfarbe = wm_user + 229;');
			kernprogrammliste.add('wm_pakma_autoskalieren = wm_user + 230;');
			kernprogrammliste.add('wm_pakma_maussichtbar = wm_user + 231;');
			kernprogrammliste.add('wm_pakma_VideoIntervall = wm_user + 232;');
			kernprogrammliste.add('wm_pakma_setzeVideoFrame = wm_user + 234;');
			kernprogrammliste.add('wm_pakma_InitSeriellMaus = wm_user + 235;');
			kernprogrammliste.add('wm_kern_Vorb_SeriellMaus = wm_user + 236;');
			kernprogrammliste.add('wm_pakma_GetSeriellMausValue = wm_user + 237;');
			kernprogrammliste.add('wm_kern_GetSeriellMausValue_Receive = wm_user + 238;');
			kernprogrammliste.add('wm_pakma_SetSeriellMausInterval = wm_user + 239;');
			kernprogrammliste.add('wm_pakma_InitCassy = wm_user + 240;');
			kernprogrammliste.add('wm_kern_Vorb_Cassy = wm_user + 241;');
			kernprogrammliste.add('wm_pakma_SetCassyValue = wm_user + 242;');
			kernprogrammliste.add('wm_pakma_GetCassyValue = wm_user + 243;');
			kernprogrammliste.add('wm_kern_GetCassyValue_Receive = wm_user + 244;');
			kernprogrammliste.add('wm_pakma_Cassy_m_bereich = wm_user + 245;');
			kernprogrammliste.add('wm_pakma_SetCassyInterval = wm_user + 246;');
			kernprogrammliste.add('wm_pakma_SetReproCassy = wm_user + 247;');
			kernprogrammliste.add('wm_pakma_SetAnzahlMessungenCassy = wm_user + 248;');
			kernprogrammliste.add('wm_pakma_SetTriggerCassy = wm_user + 249;');


			// bis hier

			kernprogrammliste.add('             ScrollRange = 40;');
			kernprogrammliste.add('             Fehlerfile  = ''\t.err'';             {&CK7}');
			kernprogrammliste.add('             Startbat    = ''\tpcstart.bat'';      {&CK7}');
			kernprogrammliste.add('             Errsuchbat  = ''\tpcsuch.bat'';       {&CK7}');
			kernprogrammliste.add('             RuntimeErrorFile  = ''\t.err'';       {&CK7}');
			kernprogrammliste.add('fschwarz=1;');
			kernprogrammliste.add('fdunkelrot=2;');
			kernprogrammliste.add('fdunkelgruen=3;');
			kernprogrammliste.add('fdunkelgelb=4;');
			kernprogrammliste.add('fdunkelblau=5;');
			kernprogrammliste.add('fdunkelviolett=6;');
			kernprogrammliste.add('fdunkeltuerkis=7;');
			kernprogrammliste.add('fhellgrau=8;');
			kernprogrammliste.add('fdunkelgrau=9;');
			kernprogrammliste.add('frot=10;');
			kernprogrammliste.add('fgruen=11;');
			kernprogrammliste.add('fgelb=12;');
			kernprogrammliste.add('fblau=13;');
			kernprogrammliste.add('fviolett=14;');
			kernprogrammliste.add('ftuerkis=15;');
			kernprogrammliste.add('fweiss=16;');
			kernprogrammliste.add('mwWarten__ = 0;');
			kernprogrammliste.add('mmAlt__ = 0;');
			kernprogrammliste.add('mmSeriellMaus__ = 1;');
			kernprogrammliste.add('mmCassy__ = 2;');
			kernprogrammliste.add('mess_modus_i = 0;');
			kernprogrammliste.add('mess_modus_f = 1;');

			kernprogrammliste.add('cassy_s_error = 0;');
			kernprogrammliste.add('cassy_s_u_meter = 110;');
			kernprogrammliste.add('U100V = 111;');
			kernprogrammliste.add('U30V = 112;');
			kernprogrammliste.add('U10V = 113;');
			kernprogrammliste.add('U3V = 114;');
			kernprogrammliste.add('U1V = 115;');
			kernprogrammliste.add('U300mV = 116;');
			kernprogrammliste.add('cassy_s_a_meter = 120;');
			kernprogrammliste.add('I3A = 121;');
			kernprogrammliste.add('I1A = 122;');
			kernprogrammliste.add('I300mA = 123;');
			kernprogrammliste.add('I100mA = 124;');
			kernprogrammliste.add('cassy_s_zaehlen = 140;');
			kernprogrammliste.add('cassy_s_vor_rueck = 160;');
			kernprogrammliste.add('trigger_off = 0;');
			kernprogrammliste.add('trigger_rising = 1;');
			kernprogrammliste.add('trigger_falling = 2;');
			kernprogrammliste.add('trigger_both = 3;');

			kernprogrammliste.add('{R   0}var ausgabe:tvariable;');
			kernprogrammliste.add('{R   0}  	 pakma_nachricht:tmsg;');
			kernprogrammliste.add('           pgm_ablauf: pgm_lauf_modus;');

			kernprogrammliste.add('type');

			kernprogrammliste.add('  TMyApplication = object(TApplication)');
			kernprogrammliste.add('    procedure InitMainWindow; virtual;');
			kernprogrammliste.add('  end;');

			kernprogrammliste.add('type');

			kernprogrammliste.add('	PKern = ^TKern;');
			kernprogrammliste.add('	TKern = object(TWindow)');
			kernprogrammliste.add('	 cf_pakma: word;');
			kernprogrammliste.add('schleifenzeit_warten__, repro__:boolean;');
			kernprogrammliste.add('getcomvalue_value,getimportvalue_value, schleifenzeit_zeit__,');
			kernprogrammliste.add('SeriellMaus_Intervall__, getcassyvalue_value,Cassy_Intervall__:real;');
			kernprogrammliste.add('getseriellmaus_value: array[1..4] of record');
			kernprogrammliste.add('X: Real; Y: Real; end;');
			kernprogrammliste.add('seriellmaus_comport__, MessTyp__, MessWarten__, MessModus__,BoxTyp__:Integer;');
			kernprogrammliste.add('schleifenzeit_timer__:longint;');
			kernprogrammliste.add('		constructor Init(AParent: PWindowsObject; ATitle: PChar);');
			kernprogrammliste.add('destructor done; virtual;');
			kernprogrammliste.add('		PROCEDURE   zuweisung (var ziel,quelle; zielgr,quellgr:integer);');
			kernprogrammliste.add('    PROCEDURE   uebergeben;');
			kernprogrammliste.add('    FUNCTION    Schieber (ID:Integer): Real;            {&CKs}');
			kernprogrammliste.add('    FUNCTION    Schalter (ID:Integer): Real;            {&CKs}');
			kernprogrammliste.add('    FUNCTION    Taster   (ID:Integer): Real;            {&CKs}');
			kernprogrammliste.add('    PROCEDURE   Tkern_kern;');
			kernprogrammliste.add('    PROCEDURE   Foundtimer(var msg : Tmessage); virtual wm_first + wm_timer;');
			kernprogrammliste.add('    PROCEDURE   KernStarten(var Msg : TMessage); virtual  wm_first + wm_KernStarten;');
			kernprogrammliste.add('		PROCEDURE 	Nachrichten_auswerten (Var Taste:Char);');
			kernprogrammliste.add('    PROCEDURE   Beenden(Var Msg : TMessage); virtual wm_first+wm_terminateKern;');
			kernprogrammliste.add('    PROCEDURE   SofortBeenden(Var Msg : TMessage); virtual wm_first+wm_fastterminateKern;');
			kernprogrammliste.add('    PROCEDURE  Kern_mmes;');
			kernprogrammliste.add('    procedure  mes;');
			kernprogrammliste.add('		procedure  mes_p(kanal: real);');
			kernprogrammliste.add('    procedure  mes_r(kanal: real);');
			kernprogrammliste.add('    procedure  meas;');
			kernprogrammliste.add('		procedure  meas_p(kanal: real);');
			kernprogrammliste.add('    procedure  meas_s(kanal: real);');
			kernprogrammliste.add('procedure s_folg(s: string; dt: real);');
			kernprogrammliste.add('procedure vorb(Kanal: Real);');
			kernprogrammliste.add('procedure bit_aus;');
			kernprogrammliste.add('procedure bit_ein;');
			kernprogrammliste.add('procedure mausort;');
			kernprogrammliste.add('procedure mauszaehlen;');
			kernprogrammliste.add('function mes_w: real;');
			kernprogrammliste.add('function mes_wp(Kanal: Real): real;');
			kernprogrammliste.add('procedure relais(Nummer: Integer);');
			kernprogrammliste.add('procedure u_generator(u: real; k: integer);');
			kernprogrammliste.add('procedure u_meter;');
			kernprogrammliste.add('procedure zaehlen;');
			kernprogrammliste.add('procedure vor_rueck;');
			kernprogrammliste.add('procedure m_bereich(v: real; kanal: real);');
			kernprogrammliste.add('procedure repro;');
			kernprogrammliste.add('procedure original;');
			kernprogrammliste.add('procedure anzahl_mes(anzahl: real);');
			kernprogrammliste.add('procedure trigger(value: real; direction: String);');
			kernprogrammliste.add('    procedure KernStop;');
			kernprogrammliste.add('    procedure KernWeiter;');
			kernprogrammliste.add('    procedure KernEinzelschritt;');

			kernprogrammliste.add('    procedure pakma2kern_pause(var msg:tmessage); virtual wm_first + wm_kernpause;');
			kernprogrammliste.add('    procedure pakma2kern_einzelschritt(var msg:tmessage); virtual wm_first + wm_kerneinzelschritt;');
			kernprogrammliste.add('    procedure pakma2kern_geschwindigkeit(var msg:tmessage); virtual wm_first + wm_kerngeschwindigkeit;');

			// ab hier neue Messages

			kernprogrammliste.add('PROCEDURE startknopf(Var Msg:Tmessage); virtual wm_first+wm_kern_startknopf;');
			kernprogrammliste.add('procedure seriell(ComPort: Byte; DeviceAlias: String);');
			kernprogrammliste.add('procedure init_seriell(ComPort: Byte);');
			kernprogrammliste.add('function mes_w_seriell(ComPort: Byte):real;');
			kernprogrammliste.add('procedure vorb_seriell(ComPort: Byte; Ablage: Real);');
			kernprogrammliste.add('procedure getcomvalue_receive(var msg:tmessage); virtual wm_first+wm_kern_getcomvalue_receive;');
			kernprogrammliste.add('procedure maus_seriell(ComPort: Byte);');

			kernprogrammliste.add('procedure mes_p_maus(ComPort: Byte; Achse: Real);');
			kernprogrammliste.add('procedure mes_maus(ComPort: Byte);');
			kernprogrammliste.add('function mes_wp_maus(ComPort: Byte; Achse: Real):Real;');
			kernprogrammliste.add('function mes_w_maus(ComPort: Byte):Real;');
			kernprogrammliste.add('procedure vorb_maus(ComPort: Byte; Ablage: Real);');
			kernprogrammliste.add('procedure getseriellmausvalue_receive(var msg:tmessage); virtual wm_first+wm_kern_getseriellmausvalue_receive;');

			kernprogrammliste.add('procedure taste_gedrueckt(var msg:tmessage); virtual wm_first+wm_kern_taste_gedrueckt;');
			kernprogrammliste.add('procedure schleifenzeit(zeit:real);');
			kernprogrammliste.add('procedure import(filename:string);');
			kernprogrammliste.add('function mes_wp_import(spalte: Byte):real;');
			kernprogrammliste.add('function mes_w_import(spalte: Byte):real;');
			kernprogrammliste.add('procedure getimportvalue_receive(var msg:tmessage); virtual wm_first+wm_kern_getimportvalue_receive;');
			kernprogrammliste.add('procedure vorb_import(ablage: Real);');
			kernprogrammliste.add('procedure neue_zeile_import;');
			kernprogrammliste.add('procedure mes_p_import;');
			kernprogrammliste.add('procedure ablauf_ruecksetzen;');
			kernprogrammliste.add('procedure ablauf_zeigen;');
			kernprogrammliste.add('procedure Video_Intervall(Zeit: Real);');
			kernprogrammliste.add('procedure Video_Frame_(Element:String;Nr: Real);');
			kernprogrammliste.add('procedure cassy_s;');
			kernprogrammliste.add('function mes_p_cassy(Kanal: Real):Real;');
			kernprogrammliste.add('function mes_wp_cassy(Kanal: Real):Real;');
			kernprogrammliste.add('procedure vorb_cassy(Ablage: Real);');
			kernprogrammliste.add('procedure zaehlen_cassy;');
			kernprogrammliste.add('procedure vor_rueck_cassy;');
			kernprogrammliste.add('procedure u_meter_cassy;');
			kernprogrammliste.add('procedure m_bereich_cassy(v: real; kanal: real);');
			kernprogrammliste.add('procedure getcassyvalue_receive(var msg:tmessage); virtual wm_first+wm_kern_getcassyvalue_receive;');
			kernprogrammliste.add('procedure repro_cassy(reproduktion: boolean);');
			kernprogrammliste.add('procedure anzahl_mes_cassy(anzahl: real);');
			kernprogrammliste.add('procedure s_folg_cassy(s: String; dt: real);');
			kernprogrammliste.add('procedure trigger_cassy(value: real; direction: String);');

			kernprogrammliste.add('    END;');

			kernprogrammliste.add('var');
			kernprogrammliste.add('	exitadr:pointer;');
			kernprogrammliste.add('  MyApp: TMyApplication;');

			kernprogrammliste.add('{********************');
			kernprogrammliste.add(' *     TKern        *');
			kernprogrammliste.add(' ********************}');

			kernprogrammliste.AddStrings(liste_initfile);
			kernprogrammliste.add('{Prozedur TKern.KernStarten; ruft TKern_Kern auf}');
			kernprogrammliste.add('CONSTRUCTOR TKern.INIT (Aparent : PWindowsobject; Atitle : PChar);');
			kernprogrammliste.add('var datei:text; zeile:string;temp, auto_cassys:integer;');
			kernprogrammliste.add('begin');
			kernprogrammliste.add('Twindow.init(Aparent,atitle);');
			kernprogrammliste.add('MessTyp__ := mmAlt__;');
			kernprogrammliste.add('BoxTyp__ := mmAlt__;');
			kernprogrammliste.add('MessWarten__ := mwWarten__;');
			kernprogrammliste.add('SeriellMaus_Intervall__ := 0;');
			kernprogrammliste.add('Cassy_Intervall__ := 0;');
			kernprogrammliste.add('MessModus__ := mess_modus_i;');
			kernprogrammliste.add('repro__ := false;');
			kernprogrammliste.add('td:=getdirfromfile(paramstr(0));');
			kernprogrammliste.add('pd:=getdirfromfile(td);');
			kernprogrammliste.add('val(paramstr(1),pakma_hwindow,temp);');
			kernprogrammliste.add('val(paramstr(2),reprotyp,temp);');
			kernprogrammliste.add('if reprotyp=2 then val(paramstr(3),reprofaktor,temp) else reprofaktor:=1;');
			kernprogrammliste.add('val(paramstr(4),startwerte_einlesen,temp);');
			kernprogrammliste.add('val(paramstr(5),auto_cassys,temp);');
			kernprogrammliste.add('if (temp = 0) and (auto_cassys = 1) then cassy_s;');
			kernprogrammliste.add('attr.w := 0;');
			kernprogrammliste.add('attr.h := 0;');
			kernprogrammliste.add('attr.x := 0;');
			kernprogrammliste.add('attr.y := 0;');
			kernprogrammliste.add('{$S-,R-,I-,V-,B-}');
			kernprogrammliste.add('InitializeTimer__;');
			//    kernprogrammliste.add('Calibrate__;');
			kernprogrammliste.add('{$S+,R+,I+}');
			kernprogrammliste.add('schleifenzeit_zeit__:=-1;');
			kernprogrammliste.add('schleifenzeit_warten__ := True;');
			kernprogrammliste.add('schleifenzeit_timer__ := readtimer__;');
			kernprogrammliste.add('cf_pakma := registerclipboardformat(''cf_pakma'');');
			kernprogrammliste.add('ausgabefenster_anzahl__:=0;');
			kernprogrammliste.add('{$i-}');
			kernprogrammliste.add('assign(datei,td+''\elemente.tmp''); reset(datei); {$i+} if ioresult=0 then if not eof(datei) then begin');
			kernprogrammliste.add('readln(datei,zeile); repeat readln(datei,zeile); inc(ausgabefenster_anzahl__);');
			kernprogrammliste.add('new(ausgabefenster__[ausgabefenster_anzahl__-1]);');
			kernprogrammliste.add('ausgabefenster__[ausgabefenster_anzahl__-1]^.titel:=zeile;');
			kernprogrammliste.add('ausgabefenster__[ausgabefenster_anzahl__-1]^.elemente_anzahl:=0;');
			kernprogrammliste.add('repeat readln(datei,zeile); if zeile<>''Ausgabefenster__'' then begin');
			kernprogrammliste.add('inc(ausgabefenster__[ausgabefenster_anzahl__-1]^.elemente_anzahl);');
			kernprogrammliste.add('new(ausgabefenster__[ausgabefenster_anzahl__-1]^.elemente[ausgabefenster__[ausgabefenster_anzahl__-1]^.elemente_anzahl-1]);');
			kernprogrammliste.add('ausgabefenster__[ausgabefenster_anzahl__-1]^.elemente[ausgabefenster__[ausgabefenster_anzahl__-1]^.elemente_anzahl-1]^');
			kernprogrammliste.add(':=zeile; end; until eof(datei) or (zeile=''Ausgabefenster__'') until eof(datei); close(datei); end;');
			kernprogrammliste.add('start__blinken__:=true;');
			kernprogrammliste.add('start__variable__:=0;');
			kernprogrammliste.add('ablauf_an_variable__:=0;');
			kernprogrammliste.add('VideoIntervallGesetzt__:=False;');
			kernprogrammliste.add('end;');

			kernprogrammliste.add('destructor tkern.done;');
			kernprogrammliste.add('var zaehler1,zaehler2:integer;');
			kernprogrammliste.add('begin; for zaehler1:=0 to ausgabefenster_anzahl__-1 do begin');
			kernprogrammliste.add('for zaehler2:=0 to ausgabefenster__[zaehler1]^.elemente_anzahl-1 do');
			kernprogrammliste.add('dispose(ausgabefenster__[zaehler1]^.elemente[zaehler2]);');
			kernprogrammliste.add('dispose(ausgabefenster__[zaehler1]); end; restoretimer__; twindow.done; end;');

			kernprogrammliste.add('PROCEDURE TKern.Foundtimer(var msg : Tmessage);');
			kernprogrammliste.add('  Begin');
	//    kernprogrammliste.add('    Messagebeep(0);');
			kernprogrammliste.add('  end;');

			kernprogrammliste.add('PROCEDURE TKern.mes;');
			kernprogrammliste.add('begin; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__: IF Akt_Maus_St<0 THEN Pakmess_mes ELSE Kern_Mmes;');
			kernprogrammliste.add('mmSeriellMaus__: mes_maus(seriellmaus_comport__);');
			kernprogrammliste.add('mmCassy__: mes_p_cassy(1);');
			kernprogrammliste.add('end; end;');

			kernprogrammliste.add('PROCEDURE TKern.mes_p(kanal: real);');
			kernprogrammliste.add('begin; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__: IF Akt_Maus_St<0 THEN Pakmess_mes_p(kanal) ELSE Kern_Mmes;');
			kernprogrammliste.add('mmSeriellMaus__: mes_p_maus(seriellmaus_comport__, 2);');
			kernprogrammliste.add('mmCassy__: mes_p_cassy(Kanal);');
			kernprogrammliste.add('end; end;');

			kernprogrammliste.add('PROCEDURE TKern.mes_r(kanal: real);');
			kernprogrammliste.add('  BEGIN  IF Akt_Maus_St<0 THEN Pakmess_mes_r(kanal) ELSE Kern_Mmes;  END;');

			kernprogrammliste.add('PROCEDURE TKern.meas;');
			kernprogrammliste.add('  BEGIN  IF Akt_Maus_St<0 THEN Pakmess_mes ELSE Kern_Mmes;  END;');

			kernprogrammliste.add('PROCEDURE TKern.meas_p(kanal: real);');
			kernprogrammliste.add('  BEGIN  IF Akt_Maus_St<0 THEN Pakmess_mes_p(kanal) ELSE Kern_Mmes;  END;');

			kernprogrammliste.add('PROCEDURE TKern.meas_s(kanal: real);');
			kernprogrammliste.add('	BEGIN  IF Akt_Maus_St<0 THEN Pakmess_mes_r(kanal) ELSE Kern_Mmes;  END;');

			kernprogrammliste.add('function TKern.mes_w: real;');
			kernprogrammliste.add('begin; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__: mes_w := ppakmes.mes_w;');
			kernprogrammliste.add('mmSeriellMaus__: mes_w := mes_w_maus(SeriellMaus_ComPort__);');
			kernprogrammliste.add('mmCassy__: mes_w := mes_wp_cassy(1);');
			kernprogrammliste.add('end; end;');

			kernprogrammliste.add('function TKern.mes_wp(Kanal: Real): real;');
			kernprogrammliste.add('begin; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__: mes_wp := ppakmes.mes_wp(Kanal);');
			kernprogrammliste.add('mmSeriellMaus__: mes_wp := mes_wp_maus(SeriellMaus_ComPort__, Kanal);');
			kernprogrammliste.add('mmCassy__: mes_wp := mes_wp_cassy(kanal);');
			kernprogrammliste.add('end; end;');

			kernprogrammliste.add('procedure TKern.s_folg(s: string; dt: real);');
			kernprogrammliste.add('begin; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__: ppakmes.s_folg(s, dt);');
			kernprogrammliste.add('mmSeriellMaus__: begin; SendMessage(Pakma_HWindow, wm_pakma_setseriellmausinterval,');
			kernprogrammliste.add('SeriellMaus_ComPort__, Round(dt * 1000)); SeriellMaus_Intervall__ := dt * 1000; end;');
			kernprogrammliste.add('mmCassy__: s_folg_cassy(s, dt);');
			kernprogrammliste.add('end; end;');

			kernprogrammliste.add('procedure TKern.vorb(Kanal: Real);');
			kernprogrammliste.add('begin; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__: ppakmes.vorb(Kanal);');
			kernprogrammliste.add('mmSeriellMaus__: vorb_maus(SeriellMaus_ComPort__, Kanal);');
			kernprogrammliste.add('mmCassy__: vorb_cassy(Kanal);');
			kernprogrammliste.add('end; end;');

			kernprogrammliste.add('procedure TKern.bit_aus;');
			kernprogrammliste.add('begin; MessTyp__ := mmAlt__; ppakmes.bit_aus; end;');

			kernprogrammliste.add('procedure TKern.bit_ein;');
			kernprogrammliste.add('begin; MessTyp__ := mmAlt__; ppakmes.bit_ein; end;');

			kernprogrammliste.add('procedure TKern.mausort;');
			kernprogrammliste.add('begin; MessTyp__ := mmAlt__; ppakmes.mausort; end;');

			kernprogrammliste.add('procedure TKern.mauszaehlen;');
			kernprogrammliste.add('begin; MessTyp__ := mmAlt__; ppakmes.mauszaehlen; end;');

			kernprogrammliste.add('procedure TKern.relais(Nummer: Integer);');
			kernprogrammliste.add('begin; MessTyp__ := mmAlt__; ppakmes.relais(Nummer); end;');

			kernprogrammliste.add('procedure TKern.u_generator(u: real; k: integer);');
			kernprogrammliste.add('begin; MessTyp__ := mmAlt__; ppakmes.u_generator(u, k); end;');

			kernprogrammliste.add('procedure TKern.u_meter;');
			kernprogrammliste.add('begin; MessTyp__ := BoxTyp__; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__, mmSeriellMaus__: ppakmes.u_meter;');
			kernprogrammliste.add('mmCassy__: u_meter_cassy;');
			kernprogrammliste.add('end;end;');

			kernprogrammliste.add('procedure TKern.zaehlen;');
			kernprogrammliste.add('begin; MessTyp__ := BoxTyp__; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__, mmSeriellMaus__: ppakmes.zaehlen;');
			kernprogrammliste.add('mmCassy__: zaehlen_cassy;');
			kernprogrammliste.add('end;end;');

			kernprogrammliste.add('procedure TKern.vor_rueck;');
			kernprogrammliste.add('begin; MessTyp__ := BoxTyp__; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__, mmSeriellMaus__: ppakmes.vor_rueck;');
			kernprogrammliste.add('mmCassy__: vor_rueck_cassy;');
			kernprogrammliste.add('end;end;');

			kernprogrammliste.add('procedure TKern.m_bereich(v:real; kanal: real);');
			kernprogrammliste.add('begin; case BoxTyp__ of');
			kernprogrammliste.add('mmAlt__, mmSeriellMaus__: ppakmes.m_bereich(v, kanal);');
			kernprogrammliste.add('mmCassy__: m_bereich_cassy(v, kanal);');
			kernprogrammliste.add('end;end;');

			kernprogrammliste.add('procedure TKern.repro;');
			kernprogrammliste.add('begin; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__, mmSeriellMaus__: ppakmes.repro;');
			kernprogrammliste.add('mmCassy__: repro_cassy(true);');
			kernprogrammliste.add('end;end;');

			kernprogrammliste.add('procedure TKern.original;');
			kernprogrammliste.add('begin; case MessTyp__ of');
			kernprogrammliste.add('mmAlt__, mmSeriellMaus__: ppakmes.original;');
			kernprogrammliste.add('mmCassy__: repro_cassy(false);');
			kernprogrammliste.add('end;end;');

			kernprogrammliste.add('procedure TKern.anzahl_mes(anzahl: real);');
			kernprogrammliste.add('begin; case BoxTyp__ of');
			kernprogrammliste.add('mmCassy__: anzahl_mes_cassy(anzahl);');
			kernprogrammliste.add('end;end;');

			kernprogrammliste.add('procedure TKern.trigger(value: real; direction: String);');
			kernprogrammliste.add('begin; case BoxTyp__ of');
			kernprogrammliste.add('mmCassy__: trigger_cassy(value, direction);');
			kernprogrammliste.add('end;end;');

			kernprogrammliste.add('PROCEDURE TKern.Kern_Mmes;');
			kernprogrammliste.add('var msg:tmsg;');
			kernprogrammliste.add('    i:integer;');
			kernprogrammliste.add('		wmt_zeit:longint;');
			kernprogrammliste.add('    weiter:boolean;');
			kernprogrammliste.add('BEGIN');
			kernprogrammliste.add('  IF Akt_Maus_St=0 THEN BEGIN Maus_Mes; Exit END;');
			kernprogrammliste.add('  for i:=1 to Akt_Maus_St do begin');
			kernprogrammliste.add('    setcapture(HWindow);');
			kernprogrammliste.add('    repeat');
			kernprogrammliste.add('      if peekmessage(msg,0,WM_MouseMove, WM_MouseMove, pm_remove) and (msg.lparam<>mmsg.lparam ) then begin');
			kernprogrammliste.add('          Zeit:=Systemzeit;');
			kernprogrammliste.add('          mmsg:=msg;');
			kernprogrammliste.add('          IF Zeit-LetzteMausZeit>20 THEN BEGIN');
			kernprogrammliste.add('              LetzteMausZeit:=Zeit;');
			kernprogrammliste.add('              LetzteZeit:=Zeit-25;');
			kernprogrammliste.add('              END;');
			kernprogrammliste.add('          END;');
			kernprogrammliste.add('      if peekmessage(msg,0,WM_Timer, WM_Timer, pm_remove) then begin');
			kernprogrammliste.add('          WMT_Zeit:=Systemzeit;');
			kernprogrammliste.add('          IF WMT_Zeit-LetzteZeit>40 then Zeit:=WMT_Zeit;');
			kernprogrammliste.add('          END;');
			kernprogrammliste.add('    until (Zeit-LetzteZeit>=25) OR (REPROTYP=1);');
			kernprogrammliste.add('    LetzteZeit:=LetzteZeit+25;');
			kernprogrammliste.add('    releasecapture;');
			kernprogrammliste.add('  end;{for}');
			kernprogrammliste.add('	Maus_Mes;');
			kernprogrammliste.add('END;');

			kernprogrammliste.add('PROCEDURE TKern.TKern_Kern;');
			kernprogrammliste.add('Procedure Null; begin end;');
			kernprogrammliste.add('Function Value(s:String):Real; var r:real; err:integer;');
			kernprogrammliste.add('  begin val(s,r,err); if err>0 then val(copy(s,1,err-1),r,err); value:=r end;');
			kernprogrammliste.add('Procedure Grafen_loeschen; begin sendmessage(Pakma_HWindow, wm_pakma_cleargraf, 0, 0) end;');
			kernprogrammliste.add('Procedure Neu_Graf;        begin sendmessage(Pakma_HWindow, wm_pakma_neugraf  , 0, 0) end;{&CKn}');
			kernprogrammliste.add('var ausg_wert: real;');
			kernprogrammliste.add('{P   0}procedure kern;');
			kernprogrammliste.add('{P   0}procedure kern_initialisierung;forward;');
			kernprogrammliste.add('{P   0}procedure kern_erweiterung;forward;');

			kernprogrammliste.addstrings(liste_varfile);
			kernprogrammliste.addstrings(liste_startfile);
			kernprogrammliste.addstrings(liste_pasfile);

			kernprogrammliste.add('BEGIN {Kern}');
			kernprogrammliste.add('  settimer(Hwindow,2,50,nil);{}');
			kernprogrammliste.add('  Zeit:=Systemzeit;');
			kernprogrammliste.add('  LetzteZeit:=Zeit;');
			kernprogrammliste.add('  LetzteMausZeit:=Zeit;');
			kernprogrammliste.add('  pgm_ablauf:=pl_lauf;');

			kernprogrammliste.add('  kern;');
			kernprogrammliste.add('  deinit_mes;');
			kernprogrammliste.add('  killtimer(Hwindow,2);{}');
			kernprogrammliste.add('End;  {Kern}');

			kernprogrammliste.add('procedure TKern.KernWeiter;');
			kernprogrammliste.add('  BEGIN');
	//    kernprogrammliste.add('    Setwindowtext(HWindow, Pgm_Kopfzeile[Reprotyp,true]);');
	//		kernprogrammliste.add('    UpdateWindow(HWindow);');
			kernprogrammliste.add('		pgm_ablauf:=pl_lauf;');
			kernprogrammliste.add('    mess_weiter;');
			kernprogrammliste.add('  END;');

			kernprogrammliste.add('procedure TKern.KernEinzelschritt;');
			kernprogrammliste.add('  BEGIN');
	//		kernprogrammliste.add('		Setwindowtext(HWindow, Pgm_Kopfzeile[Reprotyp,false]);');
			kernprogrammliste.add('    IF pgm_ablauf=pl_lauf');
			kernprogrammliste.add('      THEN begin pgm_ablauf:=pl_stop; mess_warten end');
			kernprogrammliste.add('      ELSE begin pgm_ablauf:=pl_einzel; mess_weiter end;');
			kernprogrammliste.add('  END;');

			kernprogrammliste.add('procedure TKern.KernStop;');
			kernprogrammliste.add('  BEGIN');
	 //		kernprogrammliste.add('    Setwindowtext(HWindow, Pgm_Kopfzeile[Reprotyp,false]);');
			kernprogrammliste.add('    pgm_ablauf:=pl_stop;');
			kernprogrammliste.add('    mess_warten;');
			kernprogrammliste.add('  END;');

			kernprogrammliste.add('PROCEDURE TKern.Nachrichten_auswerten (Var Taste:Char);');
			kernprogrammliste.add('var hs2:string;');
			kernprogrammliste.add('var mouseX:Integer;');
			kernprogrammliste.add('    Mausziehen:Boolean;');
			kernprogrammliste.add('    NextWdh:Longint;');
			kernprogrammliste.add('    VorTaste:Char;');
			kernprogrammliste.add('const StrgFlag:Boolean = False;');
			kernprogrammliste.add('const Msg:TMessage=(Receiver:0; Message:0; WParam:0; LParam:0);');
			kernprogrammliste.add('  BEGIN');
			kernprogrammliste.add('    IF (pgm_ablauf=pl_einzel) THEN');
			kernprogrammliste.add('			BEGIN');
	//		kernprogrammliste.add('        mess_warten;');
			kernprogrammliste.add('        pgm_ablauf:=pl_stop;');
			kernprogrammliste.add('			END;');
			kernprogrammliste.add('    taste:=#0;');
			kernprogrammliste.add('    repeat');
			kernprogrammliste.add('yield;');
	(*		kernprogrammliste.add('			VorTaste:=Taste;');
	//		kernprogrammliste.add('      UpdateWindow(HWindow);');
			kernprogrammliste.add('      peekmessage(pakma_nachricht, self.hwindow, 0, WM_Keyfirst-1, pm_Remove);');
			kernprogrammliste.add('      IF peekmessage(pakma_nachricht, self.hwindow, wm_keyFirst, wm_KeyLast, pm_remove) THEN');
			kernprogrammliste.add('        if (pakma_nachricht.message=wm_keyUp) AND (pakma_nachricht.wparam=17) then StrgFlag:=False ELSE');
			kernprogrammliste.add('        if pakma_nachricht.message=wm_keyDown then begin');
			kernprogrammliste.add('         taste := chr(pakma_nachricht.wparam);');
	(*	kernprogrammliste.add('         CASE taste OF');
			kernprogrammliste.add('           #17: StrgFlag:=True;');
			kernprogrammliste.add('					 #9 : IF StrgFlag THEN postmessage(Pakma_HWindow, wm_mdinext, 0,0);');
			kernprogrammliste.add('			''A''..''Z'': taste:=chr(ord(taste)+32);');
			kernprogrammliste.add('					 #27,#32,#13,#16: postmessage(Pakma_HWindow, wm_pakma_taste, ord(taste),0);');
			kernprogrammliste.add('					 end;');*)
	//		kernprogrammliste.add('postmessage(Pakma_HWindow, wm_pakma_taste, ord(taste),0);');
	//		kernprogrammliste.add('         end;');
			kernprogrammliste.add('      until pgm_ablauf<>pl_stop;');
			kernprogrammliste.add('END;');

			kernprogrammliste.add('PROCEDURE TKern.zuweisung (var ziel,quelle; zielgr,quellgr:integer);');
			kernprogrammliste.add('type direkt = array[0..maxint] of byte;');
			kernprogrammliste.add('var i:integer; w:real;');
			kernprogrammliste.add('  begin');
			kernprogrammliste.add('    case quellgr of');
			kernprogrammliste.add('      1: begin');
			kernprogrammliste.add('           w:= byte(quelle);');
			kernprogrammliste.add('					 zuweisung(ziel,w,zielgr,sizeof(w));');
			kernprogrammliste.add('        end;');
			kernprogrammliste.add('      2: begin');
			kernprogrammliste.add('					 w:= integer(quelle);');
			kernprogrammliste.add('           zuweisung(ziel,w,zielgr,sizeof(w));');
			kernprogrammliste.add('        end;');
			kernprogrammliste.add('			4: begin');
			kernprogrammliste.add('           w:= longint(quelle);');
			kernprogrammliste.add('           zuweisung(ziel,w,zielgr,sizeof(w));');
			kernprogrammliste.add('        end;');
			kernprogrammliste.add('      else');
			kernprogrammliste.add('        for i:=0 to zielgr-1 do direkt(ziel)[i]:=direkt(quelle)[i mod quellgr];');
			kernprogrammliste.add('      end;');
			kernprogrammliste.add('  end;');

			kernprogrammliste.add('PROCEDURE TKern.uebergeben;');
			kernprogrammliste.add('var Handle : THandle;');
			kernprogrammliste.add('    groesse : longint;');
			kernprogrammliste.add('    uebergabe : PVariable;');

			kernprogrammliste.add('begin');
			kernprogrammliste.add('  if (reprotyp<>1) and (schleifenzeit_zeit__=-1) and (ablauf_an_variable__=1) and');
			kernprogrammliste.add('  (MessWarten__ = mwWarten__) then nomess_verzoegerung else if schleifenzeit_warten__ then');
			kernprogrammliste.add('  schleifenzeit(schleifenzeit_zeit__ / 1000);');
			kernprogrammliste.add('  schleifenzeit_warten__ := True;');
			kernprogrammliste.add('  MessWarten__ := mwWarten__;');
			kernprogrammliste.add('  groesse := sizeof(ausgabe);');
			kernprogrammliste.add('  handle := Globalalloc(gmem_Moveable,groesse);');
			kernprogrammliste.add('  uebergabe := Globallock(Handle);');
			kernprogrammliste.add('  uebergabe^ := ausgabe;');
			kernprogrammliste.add('  Globalunlock(Handle);');

			kernprogrammliste.add('  OpenClipboard(Hwindow);');
			kernprogrammliste.add('	EmptyClipboard;');
			kernprogrammliste.add('  SetClipboardData(cf_pakma, Handle);');
			kernprogrammliste.add('  CloseClipboard;');
			kernprogrammliste.add('if VideoIntervallGesetzt__ then sendmessage(pakma_hwindow, wm_pakma_VideoIntervall, 1, Round(VideoIntervall__ * 1000));');
			kernprogrammliste.add('{$ifdef dt}if not VideoIntervallGesetzt__ then');
			kernprogrammliste.add('sendmessage(pakma_hwindow, wm_pakma_VideoIntervall, 2, Round(VideoIntervall__ * 1000));{$endif}');
			//	kernprogrammliste.add('	setfocus(Hwindow);');
			kernprogrammliste.add('end;');

			kernprogrammliste.add('FUNCTION TKern.Schieber (ID:Integer):Real;                      {&CKs}');
			kernprogrammliste.add('  TYPE realparam = Record CASE Integer OF 0: (WP:Word; LP:Longint);');
			kernprogrammliste.add('                                          1: (Wert: Real);           END;');
			kernprogrammliste.add('  VAR messageparam: realparam;');
			kernprogrammliste.add('BEGIN');
			kernprogrammliste.add('  sendmessage(Pakma_HWindow, wm_pakma_rschieber, ID, 0);');
			kernprogrammliste.add('  getmessage(pakma_nachricht, self.hwindow,wm_pakma_gschieber, wm_pakma_gschieber);');
			kernprogrammliste.add('  messageparam.WP:=Pakma_Nachricht.WParam;');
			kernprogrammliste.add('  messageparam.LP:=Pakma_Nachricht.LParam;');
			kernprogrammliste.add('  Schieber:=messageparam.Wert;');
			kernprogrammliste.add('END;');

			kernprogrammliste.add('FUNCTION TKern.Schalter (ID:Integer):Real;                      {&CKs}');
			kernprogrammliste.add('BEGIN');
			kernprogrammliste.add('  IF Schieber(ID)<1 THEN Schalter:=0 ELSE Schalter:=1;');
			kernprogrammliste.add('END;');

			kernprogrammliste.add('FUNCTION TKern.Taster (ID:Integer):Real;                        {&CKs}');
			kernprogrammliste.add('BEGIN');
			kernprogrammliste.add('  IF Schieber(ID)<1 THEN Taster:=0 ELSE Taster:=1;');
			kernprogrammliste.add('END;');

			kernprogrammliste.add('PROCEDURE TKern.Beenden(Var msg: TMessage);');
			kernprogrammliste.add('BEGIN {Beenden}');
			kernprogrammliste.add('  remove_errfile;');
			kernprogrammliste.add('	closewindow;');
			kernprogrammliste.add('	halt;');
			kernprogrammliste.add('END;  {Beenden}');

			kernprogrammliste.add('PROCEDURE TKern.SofortBeenden(Var msg: TMessage);');
			kernprogrammliste.add('BEGIN');
			kernprogrammliste.add('  deinit_mes;');
			kernprogrammliste.add('  remove_errfile;');
			kernprogrammliste.add('  sendmessage(Pakma_HWindow, wm_pakma_endmess, 0, 0);');
			kernprogrammliste.add('  closewindow; {&SB0: neu}');
			kernprogrammliste.add('  halt;');
			kernprogrammliste.add('END;');

			kernprogrammliste.add('procedure tkern.pakma2kern_pause(var msg:tmessage);');
			kernprogrammliste.add('begin');
			kernprogrammliste.add('  if pgm_ablauf=pl_stop then kernweiter else if pgm_ablauf=pl_lauf then kernstop;');
			kernprogrammliste.add('end;');

			kernprogrammliste.add('procedure tkern.pakma2kern_einzelschritt(var msg:tmessage);');
			kernprogrammliste.add('begin');
			kernprogrammliste.add('  kerneinzelschritt;');
			kernprogrammliste.add('end;');

			kernprogrammliste.add('procedure tkern.pakma2kern_geschwindigkeit(var msg:tmessage);');
			kernprogrammliste.add('begin');
			kernprogrammliste.add('  Reprofaktor :=1/(exp((max__(msg.wparam,1)/10)*ln(10))/100);');
			kernprogrammliste.add('	recalc_Waits (Reprofaktor);');
			kernprogrammliste.add('end;');

			kernprogrammliste.add('{************************');
			kernprogrammliste.add(' *     TMyApplication   *');
			kernprogrammliste.add(' ************************}');

			kernprogrammliste.add('PROCEDURE errorproc;far;');
			kernprogrammliste.add('const errormsg:array[200..216] of pchar = (');
			kernprogrammliste.add('					''Division durch 0'',''Fehler bei Bereichspr¸fung'',''Stack-‹berlauf'',');
			kernprogrammliste.add('					''Heap-‹berlauf'',''Ung¸ltige Zeigeroperation'',''Gleitkomma¸berlauf'',');
			kernprogrammliste.add('					''Gleitkommaunterlauf'',''Ung¸ltige Gleitkomma-Operation'','''','''',');
			kernprogrammliste.add('					''Fehler bei abstrakter Methode'','''','''','''','''',');
			kernprogrammliste.add('					''Arithmetischer ‹berlauf (nur bei Integer)'',''Schutzverletzung'');');
			kernprogrammliste.add('const hexziffer:array[0..15] of char = (''0'',''1'',''2'',''3'',''4'',''5'',''6'',''7'',''8'',''9'',''a'',''b'',''c'',''d'',''e'',''f'');');

			kernprogrammliste.add('var dest:text;');
			kernprogrammliste.add('		line,line2,line3, addr,fehler,fehlernrstring, fehlerzusatz:string;');
			kernprogrammliste.add('		num:word;');
			kernprogrammliste.add('		fehlernr, ExecRes, ergebnis: longint;');
			kernprogrammliste.add('		_str: Array[0..255] of char;');

			kernprogrammliste.add('		Msg  : TMsg;');

			kernprogrammliste.add('	begin');
			kernprogrammliste.add('		exitproc:=exitadr;');
			kernprogrammliste.add('		if exitcode<>0 then begin');
			kernprogrammliste.add('			deinit_mes;');
			kernprogrammliste.add('			remove_errfile;');
			kernprogrammliste.add('				begin');
			kernprogrammliste.add('					fehlernr:=exitcode;');
			kernprogrammliste.add('					assign(dest, td+errsuchbat);');
			kernprogrammliste.add('          rewrite(dest);');
			kernprogrammliste.add('          num:=ofs(erroraddr^);');
			kernprogrammliste.add('          addr:='''';');
			kernprogrammliste.add('          repeat');
			kernprogrammliste.add('            addr:=hexziffer[num mod 16]+addr; num:=num div 16;');
			kernprogrammliste.add('          until num=0;');
			kernprogrammliste.add('					writeln(dest, ''tpcw.exe /f1:'' + addr + '' ''');
			kernprogrammliste.add('								+td+''\kern.pas /q > ''+td+runtimeerrorfile);');
			kernprogrammliste.add('          close(dest);');

			kernprogrammliste.add('if exitcode in [200..216] then fehler := '' (''+strpas(errormsg[fehlernr])+'')''');
			kernprogrammliste.add('else fehler := '' (Unbekannter Fehler)'';');
			kernprogrammliste.add('str(fehlernr, fehlernrstring);');
			kernprogrammliste.add('fehlerzusatz := '''';');
			kernprogrammliste.add('if exitcode in [205, 206] then fehlerzusatz := chr(13) + chr(13) + ''Eventuell die "ungenaue '' + ');
			kernprogrammliste.add('''Fehlerbehandlung" unter'' + chr(13) + ''Datei -> PAKMA-Einstellungen einschalten.'';');
			kernprogrammliste.add('strpcopy(_str,''Laufzeitfehler ''+fehlernrstring+fehler+'' an Adresse 1:''+addr+''.'' + fehlerzusatz);');

			kernprogrammliste.add('          Messagebox(0,_str,''Fehler im Kernprogramm'',mb_iconexclamation);');
			kernprogrammliste.add('          strpcopy(_str,td+errsuchbat);');
			kernprogrammliste.add('          ExecRes := WinExec(_str, sw_hide);');
			kernprogrammliste.add('          IF ExecRes > 32 THEN');
			kernprogrammliste.add('            WHILE GetModuleUsage(ExecRes) > 0 DO');

			kernprogrammliste.add('	      IF PeekMessage(Msg,0,0,0,pm_remove) THEN DispatchMessage(Msg);');

	(*		kernprogrammliste.add('          assign(dest,fehlerfile);');
			kernprogrammliste.add('          append(dest);');
			kernprogrammliste.add('          writeln(dest,strpas(errormsg[fehlernr]));');
			kernprogrammliste.add('          close(dest);');*)
			kernprogrammliste.add('          postmessage(Pakma_HWindow, wm_pakma_endmess, 0, 0);');
			kernprogrammliste.add('          erroraddr:=nil;');

			kernprogrammliste.add('        end;');
			kernprogrammliste.add('      end;');
			kernprogrammliste.add('  end;');

			kernprogrammliste.add('PROCEDURE TMyapplication.InitMainWindow;');
			kernprogrammliste.add('Begin');
			kernprogrammliste.add('  mainwindow := NEW(PKern,Init(nil,Pgm_Kopfzeile[Reprotyp,true]));');
			kernprogrammliste.add('end;');

			kernprogrammliste.add('begin');
			kernprogrammliste.add('  exitadr:=exitproc; exitproc:=@errorproc;');
			kernprogrammliste.add('  MyApp.Init(''MyProgram'');');
			kernprogrammliste.add('	postmessage(Pakma_HWindow, wm_pakma_startmess, MyApp.Mainwindow^.HWindow, 0);    {&CK-}');
			kernprogrammliste.add('	MyApp.Run;');
			kernprogrammliste.add('	MyApp.Done;');
			kernprogrammliste.add('end.');

			fehlernr := parsestringparameters('element_sichtbar');
			if (fehlernr <> -1) and (fehlernr < 1000) then
			begin
				Enabled := True;
				mProgrammeditorClick(pakmaform);
				ewindow.Display_Message('Die Parameterliste f¸r den Befehl Element_Sichtbar('''', ..., Sichtbar) ist fehlerhaft.', fehlernr - 1,fehlernr - 1);
			end;
			if (fehlernr <> -1) and (fehlernr >= 1000) then
			begin
				Enabled := True;
				mKernprogrammErweiterungClick(pakmaform);
				eXwindow.Display_Message('Die Parameterliste f¸r den Befehl Element_Sichtbar('''', ..., Sichtbar) ist fehlerhaft.', fehlernr - 1001,fehlernr - 1001);
			end;
			if fehlernr = -1 then
			begin
				fehlernr := parsestringparameters('element_linienfarbe');
				if (fehlernr <> -1) and (fehlernr < 1000) then
				begin
					Enabled := True;
					mProgrammeditorClick(pakmaform);
					ewindow.Display_Message('Die Parameterliste f¸r den Befehl Element_LinienFarbe('''', ..., Farbe) ist fehlerhaft.', fehlernr - 1,fehlernr - 1);
				end;
				if (fehlernr <> -1) and (fehlernr >= 1000) then
				begin
					Enabled := True;
					mKernprogrammErweiterungClick(pakmaform);
					eXwindow.Display_Message('Die Parameterliste f¸r den Befehl Element_LinienFarbe('''', ..., Farbe) ist fehlerhaft.', fehlernr - 1001,fehlernr - 1001);
				end;
			end;
			if fehlernr = -1 then
			begin
				fehlernr := parsestringparameters('element_fuellfarbe');
				if (fehlernr <> -1) and (fehlernr < 1000) then
				begin
					Enabled := True;
					mProgrammeditorClick(pakmaform);
					ewindow.Display_Message('Die Parameterliste f¸r den Befehl Element_FuellFarbe('''', ..., Farbe) ist fehlerhaft.', fehlernr - 1,fehlernr - 1);
				end;
				if (fehlernr <> -1) and (fehlernr >= 1000) then
				begin
					Enabled := True;
					mKernprogrammErweiterungClick(pakmaform);
					eXwindow.Display_Message('Die Parameterliste f¸r den Befehl Element_FuellFarbe('''', ..., Farbe) ist fehlerhaft.', fehlernr - 1001,fehlernr - 1001);
				end;
			end;
			if fehlernr = -1 then
			begin
				fehlernr := parsestringparameters('video_frame');
				if (fehlernr <> -1) and (fehlernr < 1000) then
				begin
					Enabled := True;
					mProgrammeditorClick(pakmaform);
					ewindow.Display_Message('Die Parameterliste f¸r den Befehl Video_Frame('''', ..., Frame-Nr.) ist fehlerhaft.', fehlernr - 1,fehlernr - 1);
				end;
				if (fehlernr <> -1) and (fehlernr >= 1000) then
				begin
					Enabled := True;
					mKernprogrammErweiterungClick(pakmaform);
					eXwindow.Display_Message('Die Parameterliste f¸r den Befehl Video_Frame('''', ..., Frame-Nr.) ist fehlerhaft.', fehlernr - 1001,fehlernr - 1001);
				end;
			end;
			kernprogrammliste.savetofile(td + '\kern.pas');
		end;
		kernprogrammliste.Free;
		liste_arrayfile.savetofile(run_arrayfile);
		liste_pasfile.Free;
		liste_usefile.Free;
		liste_initfile.Free;
		liste_arrayfile.Free;
		liste_varfile.Free;
		liste_startfile.Free;

		if fehlernr <> -1 then kern_starten := False
		else if compile then call_tpc
		else kern_starten := True;
	end;
end;

end.
