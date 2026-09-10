{************************************************
 *             P A K M A  für Windows           *
 *                                              *
 *               Unit PAKSPRAC                  *
 ************************************************

 Diese Unit stellt die Sprachroutinen für Pakma 2.99 zur Verfügung}

unit paksprac;

interface

uses classes, menus;

const 
  max_sprachzeilen = 22;
  max_sprachen = 100;

type 
  asprachliste = array[0..max_sprachzeilen] of shortstring;


function lade_sprachdatei(ndatei: shortstring; var liste: asprachliste): Byte;
procedure menue_spr(item: tmenuitem; nr: Longint);
procedure sprache_aktualisieren;

var 
  sprachliste: asprachliste;
  sprachdatei: shortstring;

implementation

uses msutils, pakconst, paksave, sysutils, dialogs, pakmain, pakglob;

{$define debug}

function lade_sprachdatei(ndatei: shortstring; var liste: asprachliste): Byte;
var 
  datei: textfile;
  zeile: shortstring;
  nr, pz: Longint;
  templiste: TStringList;
  deutsch_s_l: asprachliste;
  ist_leer: Boolean;
begin
  if not fileexists(ndatei) then lade_sprachdatei := id_datei_nicht_gefunden
  else
  begin
    assignfile(datei, ndatei);
    reset(datei);
    readln(datei, zeile);
    closefile(datei);
    if zeile <> 'Pakma-Sprachdatei' then lade_sprachdatei := id_falscher_dateityp
    else
    begin
      lade_sprachdatei := id_ok;
      templiste := TStringList.Create;
      templiste.loadfromfile(ndatei);
      liste[0] := templiste[2];
      for pz := 1 to max_sprachzeilen do liste[pz] := '';
      templiste.Delete(0);
      templiste.Delete(0);
      templiste.Delete(0);
      pz := 0;
      repeat
        if ((templiste[pz][1] = '[') and (templiste[pz][length(templiste[pz])] = ']')) or (templiste[pz] = '') then
        begin
          templiste.Delete(pz);
          dec(pz);
        end;
        inc(pz);
      until pz = templiste.Count;
      for pz := 0 to templiste.Count - 1 do
      begin
        nr := vali(wertx('||', templiste[pz], 1));
        if (nr <> 0) and (nr <= max_sprachzeilen) then liste[nr] := templiste[pz];
      end;
      ist_leer := False;
      for pz := 1 to max_sprachzeilen do if liste[pz] = '' then ist_leer := True;
      if ist_leer then if getnamefromfile(ndatei) = '\deutsch.spr' then messagedlg('Die Sprachdatei für "' + liste[0] +
            '" ist nicht auf dem aktuellen Stand. Einige Dialog-Elemente werden daher den deutschen Original-Text des Programms zeigen. Bitte besorgen Sie sich die neueste Sprachdatei mit dem Dateinamen "' +
            getnamefromfile(ndatei) + '"!', mtInformation, [mbOK], 0)
        else
        begin
          if not fileexists(pd + '\deutsch.spr') then messagedlg('The language-file for "' + liste[0] +
              '" is not up to date. Since the German language-file could not be found, some dialog-items will show the original German texts from the program. Please get the latest language-file with the filename "' +
              getnamefromfile(ndatei) + '"!', mtInformation, [mbOK], 0)
          else
          begin
            messagedlg('The language-file for "' + liste[0] +
              '" is not up to date. Missing dialog-item-translations will be replaced by the German texts from the German language-file. Please get the latest language-file with the filename "' +
              getnamefromfile(ndatei) + '"!', mtInformation, [mbOK], 0);
            lade_sprachdatei(pd + '\deutsch.spr', deutsch_s_l);
            for pz := 1 to max_sprachzeilen do if liste[pz] = '' then liste[pz] := deutsch_s_l[pz];
          end;
        end;
    end;
  end;
end;

procedure menue_spr(item: tmenuitem; nr: Longint);
begin
  {$ifdef debug}
  if nr <= max_sprachzeilen then
  begin
    {$endif}
    if sprachliste[nr] <> '' then item.Caption := wertx('||', sprachliste[nr], 2);
  end
  {$ifdef debug}
  else messagedlg('Sprachimplementierungsfehler: Max_Sprachzeilen auf ' + stri(nr) + ' erhöhen!', mtError, [mbOK], 0);
  {$endif}
end;

procedure sprache_aktualisieren;
begin
  with pakmaform do
  begin
    menue_spr(mdatei, 1);
    menue_spr(mneu, 2);
    menue_spr(moeffnen, 3);
    menue_spr(mspeichern, 4);
    menue_spr(mspeichernunter, 5);
    menue_spr(mmodulspeichern, 6);
    menue_spr(mskernprogramm, 7);
    menue_spr(msbereichsgrenzen, 8);
    menue_spr(msaktivesausgabefenster, 9);
    menue_spr(msmessdaten, 10);
    menue_spr(msmessdatenexportieren, 11);
    menue_spr(mmodulladen, 12);
    menue_spr(mlkernprogramm, 13);
    menue_spr(mlalteskernprogrammaktivieren, 14);
    menue_spr(mlbereichsgrenzen, 15);
    menue_spr(mlausgabefenster, 16);
    menue_spr(mlmessdaten, 17);
    menue_spr(mlaltemessdatenaktivieren, 18);
    menue_spr(mprojektinfostarten, 19);
    menue_spr(mvideoclipstarten, 20);
    menue_spr(msprachewaehlen, 21);
    menue_spr(mbeenden, 22);
  end;
end;

end.