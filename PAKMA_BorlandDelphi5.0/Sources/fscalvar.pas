unit fscalvar;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons, pakconst;

type
  Tscale_var = class(TForm)
    bfertig: TBitBtn;
    mid_listbox: TListBox;
    procedure FormShow(Sender: TObject);
    procedure mid_listboxClick(Sender: TObject);
    procedure bfertigClick(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    varselect: array[1..variable_maxanzahl] of Boolean;
    anzvar: Integer;
    { Public-Deklarationen }
  end;

var
  scale_var: Tscale_var;

implementation

uses pakglob, msutils, fpakrang, pakmain;

{$R *.DFM}

procedure Tscale_var.FormShow(Sender: TObject);
var 
  Source: textfile;
  line: shortstring;
  c: Integer;
begin
  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  for c := 1 to variable_maxanzahl do varselect[c] := False;
  mid_listbox.items.Clear;
  assignfile(Source, range_datfile);
  reset(Source);
  for c := 1 to 4 do readln(Source, line);
  anzvar := 0;
  while not EOF(Source) do
  begin
    for c := 1 to 3 do readln(Source, line);
    INC(anzvar);
    mid_listbox.items.add(COPY(line, 1,entry));
  end;
  closefile(Source);
end;

procedure Tscale_var.mid_listboxClick(Sender: TObject);
var 
  varname: shortstring;
  c, i: Integer;
begin
  c := mid_listbox.ItemIndex;
  varname := mid_listbox.items[mid_listbox.ItemIndex];
  if VarSelect[c + 1] then
  begin
    varname := copy(varname, 3,length(varname) - 2);
    VarSelect[c + 1] := False;
  end
  else
  begin
    varname := '> ' + varname;
    VarSelect[c + 1] := True;
  end;
  mid_listbox.items[mid_listbox.ItemIndex] := varname;
end;

procedure Tscale_var.bfertigClick(Sender: TObject);
var 
  min, max: Real48;
  c: Integer;
begin
  for c := 1 to anzvar do if VarSelect[c] then 
    begin
      getrange(c, anzvar, min, max);
      CheckGrenzen(min, max);
//      Pakmaform.Bereichsgrenzen.Save_grenzen(c, min, max);

      disable_referenz(c);{&SB96: neu}
    end;
end;

end.