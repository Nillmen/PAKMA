unit fdelvar;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons;

type
  Tfdel_var = class(TForm)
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
  fdel_var: Tfdel_var;

implementation

uses pakglob, msutils, pakmain, fpakrang;

{$R *.DFM}

procedure Tfdel_var.FormShow(Sender: TObject);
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
      mid_listbox.items.add(COPY(line, 1,c - 1));
    end;
  end;
  closefile(Source);
end;

procedure Tfdel_var.mid_listboxClick(Sender: TObject);
var 
  Source, dest: textfile;
  fsource, fdest: file;
  oldl, line, varname: shortstring;
  c, n: Integer;
  wert: Real48;
begin
  varname := mid_listbox.items[mid_listbox.ItemIndex];
  if messagedlg({$ifdef usa}'Delete Variable' + varname{$else}{$ifdef fra}'Effacer Variable?' + varname
    {$else}'Variable ' + varname + ' löschen?'{$endif}{$endif}, mtConfirmation, [mbYes, mbNo], 0) = id_Yes then
	begin
		mid_listbox.items.Delete(mid_listbox.ItemIndex);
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
      if COPY(line, 1,pos('=', line) - 1) <> varname then writeln(dest, line)
      else n := c;
    end;
    closefile(Source);
		closefile(dest);
		datei_loeschen(range_tempfile);{&SB125: geändert}
		read_datfile(Pakmaform.Bereichsgrenzen, Pakmaform.Bereichsgrenzen.Daten, Pakmaform.Bereichsgrenzen.sgGrenzen);		
  end;
end;

end.