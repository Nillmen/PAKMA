unit fsprachen;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons, ExtCtrls, paksprac;

type
  Tsprachwahl = class(TForm)
    Label1: TLabel;
    csprachen: TComboBox;
    babbruch: TBitBtn;
    bok: TBitBtn;
    procedure bokClick(Sender: TObject);
    procedure FormShow(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    sprachdateien: array[0..max_sprachen - 1] of String;
    { Public-Deklarationen }
  end;

var
  sprachwahl: Tsprachwahl;

implementation

uses pakglob, msutils, paksave, pakmain;

{$R *.DFM}


procedure Tsprachwahl.bokClick(Sender: TObject);
begin
  if sprachdateien[csprachen.ItemIndex] <> sprachdatei then
  begin
    if lade_sprachdatei(pd + '\' + sprachdateien[csprachen.ItemIndex], sprachliste) = id_ok then
    begin
      modalresult := mrOk;
      sprachdatei := pd + '\' + sprachdateien[csprachen.ItemIndex];
      if not netz then writeinistring('PAKMA.ini', 'Pakma Sprachdatei', sprachdatei);
      sprache_aktualisieren;
    end
    else
    begin
      messagedlg('Beim Laden der Sprachdatei für "' + csprachen.items[csprachen.ItemIndex] + '" mit dem Dateinamen "' + sprachdateien[csprachen.ItemIndex] +
        '" ist ein Fehler aufgetreten. Bitte überprüfen Sie die Sprachdatei und wählen eine andere Sprache!', mtError, [mbOK], 0);
      csprachen.items.Delete(csprachen.ItemIndex);
      csprachen.ItemIndex := 0;
    end;
  end;
end;

procedure Tsprachwahl.FormShow(Sender: TObject);
var 
  dateien: tsearchrec;
  altname, zeile: shortstring;
  datei: textfile;
  pz: Longint;
begin
  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  csprachen.sorted := False;
  csprachen.items.Clear;
  altname := '';
  FindFirst(pd + '\*.spr', faarchive, dateien);
  while (ioresult = 0) and (altname <> dateien.Name) do
    begin
      altname := dateien.Name;
    if dateien.Name[1] <> '.' then
    begin
      assignfile(datei, pd + '\' + dateien.Name);
      reset(datei);
      readln(datei, zeile);
      if zeile = 'Pakma-Sprachdatei' then
      begin
        readln(datei, zeile);
        readln(datei, zeile);
        csprachen.items.add(zeile + '||' + dateien.Name);
      end;
      closefile(datei);
    end;
    FindNext(dateien);
  end;
  findclose(dateien);
  csprachen.sorted := True;
  for pz := 0 to csprachen.items.Count - 1 do
  begin
    sprachdateien[pz] := wertx('||', csprachen.items[pz], 2);
    csprachen.items[pz] := wertx('||', csprachen.items[pz], 1);
    if sprachdateien[pz] = getnamefromfile(sprachdatei) then csprachen.ItemIndex := pz;
  end;
end;

end.