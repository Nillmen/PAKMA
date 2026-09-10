unit feditvar;

interface

uses
	Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
	StdCtrls, Buttons;

type
	Tfedit_var = class(TForm)
		bfertig: TBitBtn;
		mid_listbox: TListBox;
		procedure FormShow(Sender: TObject);
		procedure mid_listboxClick(Sender: TObject);
	private
		{ Private-Deklarationen }
	public
		{ Public-Deklarationen }
	end;

var
	fedit_var: Tfedit_var;

implementation

uses pakglob, msutils, pakmain, fneuvar, pakconst, fpakrang;

{$R *.DFM}

procedure Tfedit_var.FormShow(Sender: TObject);
var
	Source: textfile;
	line: shortstring;
	c: Integer;
begin
	left := (pakmaform.Width - Width) div 2 + pakmaform.left;
	top := (pakmaform.Height - Height) div 2 + pakmaform.top;
	mid_listbox.items.Clear;
	assignfile(Source, range_datfile);
	reset(Source);
	for c := 1 to 4 do readln(Source, line);
	while not EOF(Source) do
	begin
		for c := 1 to 3 do readln(Source, line);
		c := pos('=', line);
		if c > 0 then
		begin
			mid_listbox.items.add(trim(COPY(line, 1,c - 1)));
		end;
	end;
	closefile(Source);
end;

procedure Tfedit_var.mid_listboxClick(Sender: TObject);
var
	Source, dest: textfile;
	oldl, line, varname, formel, newline, newformel: shortstring;
	c: Integer;
	wert: Real48;
begin
	varname := mid_listbox.items[mid_listbox.ItemIndex];
	assignfile(Source, range_datfile);
	reset(Source);
	for c := 1 to 4 do readln(Source, line);
	oldl := '';
	c := 0;
	while not EOF(Source) do
	begin
		readln(Source, line);
		if COPY(line, 1,entry) <> COPY(oldl, 1,entry) then
		begin
			c := c + 1;
			oldl := line;
		end;
		if COPY(line, 1,pos('=', line) - 1) = varname then formel := trim(COPY(line, pos('=', line) + 1, entry - pos('=', line))) + trim(copy(line, entry * 5 + 1, formelentry));
	end;
	closefile(Source);
	new_var.mode := mEditieren;
	new_var.eid_var.Text := varname;
	new_var.eid_formula.Text := formel;
	if new_var.Showmodal = mrOk then
	begin
		if new_var.eid_formula.Text <> '' then
		begin
			compiliert := id_nicht_compiliert;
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
			oldl := '';
			c := 0;
			while not EOF(Source) do
			begin
				readln(Source, line);
				if COPY(line, 1,entry) <> COPY(oldl, 1,entry) then
				begin
					c := c + 1;
					oldl := line;
				end;
				if COPY(line, 1,pos('=', line) - 1) = varname then
				begin
					newline := varname + '=' + trim(new_var.eid_formula.Text);
					while length(newline) < entry do newline := newline + ' ';
					newformel := copy(newline, entry + 1, length(newline) - entry);
					newline := copy (newline, 1, entry) + copy(line, entry + 1, entry * 7);
					while length(newline) < 8 * entry do newline := newline + ' ';
					writeln(dest, newline + newformel);
				end
				else writeln(dest, line);
			end;
			closefile(Source);
			closefile(dest);
			datei_loeschen(range_tempfile);{&SB125: geändert}
			read_datfile(Pakmaform.Bereichsgrenzen, Pakmaform.Bereichsgrenzen.Daten, Pakmaform.Bereichsgrenzen.sgGrenzen);
		end;
	end;
end;

end.