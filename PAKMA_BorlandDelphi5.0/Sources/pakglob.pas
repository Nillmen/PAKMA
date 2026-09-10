{************************************************
 *             P A K M A  f¸r Windows           *
 *                                              *
 *               Unit PAKGLOB                   *
 ************************************************

 Diese Unit enth‰lt globale Prozeduren und Funktionen,
 sie wird von allen PAKMA-Units verwendet.

{&SB9: Ausgabefensternamen im Men¸ Fenster}
{&SB23*: Verbesserungen von Fehlern von Pakma 2.5b; * steht f¸r a-...}
{&SB28: Temp-Verzeichnis leeren}
{&SB36: Erkennung ob Win3.1 oder Win95}
{&SB38: gelegentlicher Men¸fehler beim Laden von Projekten}
{&SB41: Umlaute nun bei den Bezeichnungen erlaubt}
{&SB44: Fenster-Reihenfolge kann nur auf Befehl ge‰ndert werden}
{&SB48: Men¸umstellungsroutinen nur noch wie bei Win3.1}
{&SB63*: Verbesserungen von Fehlern von Pakma 2.5.26; * steht f¸r a-...}
{&SB75: Externe Variablen importieren}

{&CK30a-b: Zwei Bezeichner zur Verarbeitung des Kernprogramm-Befehls NEU_GRAF
{&CK29a-d: Korrigiert filecopy so, da· schreibgeschÅtzte Dateien kopierbar sind.
{-----------------énderungen von C.Kahmann bis 7/97--------------
{&CK28a-b: Bezeichner fÅr KERNINIT.INC wird wieder benîtigt.
{&CK27a-b: Erzeugung der Variablendatei KERNVARS.INC entsprechend der
           Erzeugung in RUN_NEU ergÑnzt. FÅhrte aber nicht zu Fehlern.
{&CK26a-b: Korrekturen
{&CK25a-b: Variable 'aendern' fÅr Editiersperre von Ausgabeelementen kann
				jetzt mehr als 2 ZustÑnde haben, ist dafÅr aber jetzt global und
				nicht separat fÅr jedes Ausgabefenster
{&CK24: Variablenbox bei Grafenliste darf nur 20 Zeichen pro Variable
        anzeigen.}
{&CK23a-c: Array TABSCHIEBER vom Typ SCHIEBEREINTRAG; enthÑlt Namen eines
        Schiebers und Zeiger auf das dazugehîrende Objekt.
{&CK22: Botschafts-IDs WM_PAKMA_RSCHIEBER und WM_PAKMA_GSCHIEBER zur Anfor-
        derung bzw. RÅckgabe eines Schieberwerts ans Kernprogramm

{&CK21: 3 Bezeichner zum Lîschen von Grafiken aus dem Kernprogramm heraus.
				Vorsicht: Nicht nach PAKCONST verschieben, kann vom Resourceneditor
        nicht verarbeitet werden!}
{-----------------énderungen von C.Kahmann bis 3/97--------------
{&CK20 : Korrekt adressierte Botschaften PAKMA< ->KERN, siehe PAKMAIN &CK26
{-----------------énderungen von C.Kahmann bis 11/96--------------
{&CK19 : Botschaftsbezeichner fÅr vorzeitiges Beenden des Kernprogramms
{-----------------énderungen von C.Kahmann bis 9/96--------------
{&CK18 : ergÑnzt CK17 um Feld fÅr Vergrî·erungs-Status}
{&CK17 : definiert Felder fÅr Haupt-, Bereichs-, Startwerte- und
				 Editorfenstergrî·e}

{-----------------énderungen von C.Kahmann bis 7/96--------------
{&VU16 : ƒnderung f¸r englische Version }
{-----------------énderungen von C.Kahmann bis 7/96--------------
{&CK15 : Drei Variablenfelder von LOADDATA mÅssen mit Sicherheitsabstand 1
         deklariert werden, nÑmlich VNALLNAME, MIN_ALL, MAX_ALL.}
{&CK14 : Stringarray auf sinnvolle LÑnge verkÅrzt (spart Stack)
{&CK13 : VarListe wird auf globalem Heap definiert; spart 4 KB Speicher}
{&CK12 : 7 unnîtige Dateinamen entfernt; spart Speicher.
}
{-----------------énderungen von C.Kahmann bis 29.1.96--------------
{&CK9 : Wird die Prozedur SET_KERN_INAKTIV aktiviert, hat dies zur Folge,
				da· die Warnung 'Kernprogramm lÑuft noch' nur EINMALIG angezeigt wird
        und der zweite Neustart-Aufruf tatsÑchlich zum Neustart (und wahr-
        scheinlich zum Absturz...) fÅhrt. Ist aber nicht mehr nîtig; die
        Logik zur UnterdrÅckung eines Neustarts ist an anderer Stelle
        verbessert.
{&CK10: Neue Prozedur Create_IncFiles: Erzeugt die Include-Dateien KERNVARS.INC
        und KERNARRY.INC . Dies wird zwar weiterhin von RUN_NEU erledigt, lÑ·t
        sich jetzt aber auch vom Editor aus aufrufen, damit énderungen bei den
        Ausgabevariablen auch ohne Compilieren zur VerfÅgung stehen. Die hier-
        zu notwendigen Teile sind aus RUN_NEU.PAS Åbernommen und erzeugen
        identische Dateien, jedoch ist alles weggelassen, was nur fÅr die
        Erzeugung von KERNPRG.INC gebraucht wird.
{&CK11: ErgÑnzungen, die fÅr &CK10 nîtig sind.

{-----------------énderungen von C.Kahmann bis 29.1.96--------------
{&CK7: Neue Prozedur Set_Kern_aktiv: schreibt 'Kern is running' ins Errorfile
			 (T.ERR)
{&CK8: Funktion Kern_aktiv, ÅberprÅft, ob noch 'Kern is running' gilt. (Erst
			 nachdem dieser Text beim Beenden des Kernprogramms geÑndert wird,
       ist Neustart oder öbersetzen eines Kernprogramms wieder zulÑssig).

{-----------------énderungen von C.Kahmann bis 12.3.95--------------
{&CK5: Anzahl der Variablen (bzw. jetzt Variablenfelder), die maximal vom
       Kernprogramm nach PAKMA Åbertragen werden kînnen, wird jetzt durch
			 die Konstante TVariabmax (statt frÅher '20') angegeben.
       Au·er der Deklaration insgesamt 5 énderungen in PAKGLOB.}
{&CK6: neuer Bezeichner 'run_arrayfile' fÅr Datei, aus der die
			 Felddimensionen gelesen werden}


{-----------------énderungen von C.Kahmann bis 20.12.94--------------
{&CK3: Korrektur beim Lesen der Konstanten aus PAKMA.INI (nach Hinweis Brotzeller)}
{&CK4: run_varfile entfernt, da der Bezeichner innerhalb von PAKMA
			 nicht verwendet wird und in run_neu inzwischen eine andere Bedeutung
       hat}

{-----------------énderungen von C.Kahmann bis 30.9.94--------------

Die énderungen sind nur kosmetischer Natur (und verkÅrzen den Code etwas)

{&CK1: Hier wird zusÑtzlich die Unit msutils eingebunden, in der die Funktion
       'trim' bereits definiert ist...
{&CK2: ... dafÅr kann die identisch programmierte Funktion 'trim' an diesen
       beiden Stellen gelîscht werden.}
{Bemerkung: Diese énderung wirkt sich auf den Programmbaustein PAKVARS aus;
			 dort mu· die Unit msutils ebenfalls eingebunden werden.}


{%B2 neue globale Variable f¸r Bereichsgrenzenfenster   {&&
      Pakma.pas,PakRange.pas ! }

{ƒnderungen Turtle ab dem 12.4.1995}

{&TU1: ---: Die Konstante MaximumVar wurde in ELEMENTE wohl, nicht jedoch in PAKGLOB verwendet, wo
						eine eigene Konstante TVariabMax eingef¸hrt wurde. Es sollte jedoch nur eine derartige
						Konstante geben. Sie heiﬂt jetzt Variable_MaxAnzahl und ist in MSUTILS definiert}
{Bemerkung: Nun nach PAKCONST verschoben}

{%PK Pakma.ini auf Pakma.ini umbenannt}


unit pakGlob;

interface


{&CK1: Einbinden der Unit msutils, um die Funktion TRIM Åbernehmen zu kînnen}
uses wintypes, winprocs, {BWCC,windos,}pakconst, msutils,
	Windows, SysUtils, Classes, Graphics, Forms, Controls, Menus,
	StdCtrls, Dialogs, Buttons, Messages, ExtCtrls, ComCtrls;

{const TVariabmax=20;} {&CK5:neue Zeile}
{&TU1: Diese Variable existiert bereits in den MSUTILS unter dem Name Variable_MaxAnzahl}
{Bemerkung: Nun unter PAKCONST ...}

type
  PVariable = ^TVariable;
	TVariable = array[0..Variable_MaxAnzahl] of Real48;{&CK5:TVariabmax statt 20}
  Schiebereintrag = record{&CK23a: neuer Typ}
    Name: String[20];
		PtrSchieber: Pointer;
  end;

const 
	Debug = false;

	cEvaluation = False;
	cEvaluationDateString = '30.06.2004';

	StatusLineHeight = 20;
  TextStart = 0;
  Max_Schieber = 20;{&CK23b:neue Konstante; Anzahl der maximal LESBAREN Schieber}
  wm_pakma_getdata = wm_user + 0;
	wm_pakma_startmess = wm_user + 004;
	wm_pakma_endmess = wm_user + 005;
	wm_pakma_cleargraf = wm_user + 006;{&CK21a}
	wm_pakma_neugraf = wm_user + 008;{&CK30a:neue Botschafts-ID}
	wm_pakma_rschieber = wm_user + 007;{&CK22: 2 Botschafts-IDs fÅr Schieber}
	wm_pakma_gschieber = wm_user + 208;
	wm_pakma_taste = wm_user + 213;
	wm_pakma_stempeln = wm_user + 214;

	wm_kernpause = wm_user + 209;
	wm_kerneinzelschritt = wm_user + 210;
	wm_kerngeschwindigkeit = wm_user + 211;
	wm_KernStarten = wm_user + 205;
	wm_terminateKern = wm_user + 203;
	wm_fastterminateKern = wm_user + 207;{&CK19: neuer Bezeichner}
	wm_pause = wm_user + 204;
	cm_cancelkern = 777;
	pm_drawStatusline = wm_user + 200;
	pm_EditorBeendet = wm_user + 201;
	pm_rangeBeendet = wm_user + 202;
	pm_varbeendet = wm_user + 206;

	pm_aktualisiere_schieber = wm_user + 212;

	wm_startknopf = wm_user + 215;
	wm_pakma_initcomdevice = wm_user + 216;
	wm_pakma_getcomvalue = wm_user + 217;
	wm_kern_getcomvalue_receive = wm_user + 218;
	wm_pakma_setzelinienfarbe = wm_user + 219;
	wm_pakma_cleargraf_einen = wm_user + 220;
	wm_kern_taste_gedrueckt = wm_user + 221;
	wm_kern_vorb_seriell = wm_user + 222;
	wm_pakma_ablaufbutton_blinken = wm_user + 223;
	wm_pakma_getimportvalue = wm_user + 224;
	wm_kern_getimportvalue_receive = wm_user + 225;
	wm_kern_vorb_import = wm_user + 226;
	wm_kern_neue_zeile_import = wm_user + 227;
	wm_pakma_element_sichtbar = wm_user + 228;
	wm_pakma_setzefuellfarbe = wm_user + 229;
	wm_pakma_autoskalieren = wm_user + 230;
	wm_pakma_maussichtbar = wm_user + 231;
	wm_pakma_VideoIntervall = wm_user + 232;
	wm_pakma_SetzeVideoFrame = wm_user + 234;
	wm_pakma_InitSeriellMaus = wm_user + 235;
	wm_kern_Vorb_SeriellMaus = wm_user + 236;
	wm_pakma_GetSeriellMausValue = wm_user + 237;
	wm_kern_GetSeriellMausValue_Receive = wm_user + 238;
	wm_pakma_SetSeriellMausInterval = wm_user + 239;
	wm_pakma_InitCassy = wm_user + 240;
	wm_kern_Vorb_Cassy = wm_user + 241;
	wm_pakma_SetCassyValue = wm_user + 242;
	wm_pakma_GetCassyValue = wm_user + 243;
	wm_kern_GetCassyValue_Receive = wm_user + 244;
	wm_pakma_Cassy_m_bereich = wm_user + 245;
	wm_pakma_SetCassyInterval = wm_user + 246;
	wm_pakma_SetReproCassy = wm_user + 247;
	wm_pakma_SetAnzahlMessungenCassy = wm_user + 248;
	wm_pakma_SetTriggerCassy = wm_user + 249;

	entry = 20;
  outmarker_e = 'output(';
  outmarker_d = 'ausgabe(';
  outmarker_f = 'sortie(';
  outmarker = {$ifdef usa}'output('{$else}
		{$ifdef fra}'sortie('{$else}'ausgabe('{$endif}{$endif};
	bildprozx = 0.8;
  bildprozy = 0.8;
  bildhor = 465;
	bildver = 465;
  id_neugraf = 3.75396e-29;{&CK30b:neue Konstante}
  id_cleargraf = 3.75397e-29;{&CK21b}
  id_statt_cleargraf = 3.75398e-29;{&CK21c}

  mehrfachgezeichnet: Boolean = False;

  wm_autoimport_kern_vars = wm_user + 100;{&SB77: neu}
  wm_pakma2visedit = wm_user + 101;
  wm_visedit2pakma = wm_user + 102;

  wm_pakma2pakma = 255;
	c_pakma_anfrage = 255;

var 
  filesystem: Integer;
  MENU: HMENU;
  HRefer, HKern: HWnd;{&&:neue Variable}{&CK20}
  PD,
	TD: shortstring;
	varvalue: TVariable;
  TabSchieber: array[1..Max_Schieber] of Schiebereintrag;{&CK23c:neues globales Array}
  glob_changed,
  roll,
  auto_call,
  closeall: Boolean;
  aendern_gr: Boolean;{Flag, ob Zugriff auf Grafikelemente erlaubt ist} {&CK25b:jetzt global/neuer Typ}

	repro: Boolean;{&SB118: neu}

  {&& range_attr:array[1..4] of integer; { %B2 Attribute des Bereichsgrenzen Fensters}
  {&& Range_First:Boolean;}
{&CK17: wird jetzt anders realisiert, zusÑtzlich analoge Strukturen fÅr
        Fenstergrî·e des Haupt- und Editorfensters. Neu: folgende 3 Zeilen}
type 
  TTRect = record 
    left, top, Width, Height: Integer;
		zoomed: Boolean;
	end;{&CK18: zoomed!}

var

  hauptmenue: Byte;{&SB9: neu}
	menu_updating: Boolean;

	laedt_gerade: Boolean;{&SB38: neu}

	fenster_reihenfolge_aendern: Integer;{&SB44: neu}

	hauptf_rect, rangef_rect, startf_rect, editor_rect, editorX_rect: TTRect;
	editorX_ActivePage : Integer;
	draw: array[0..4] of BOOLEAN;
	data_store: Integer;
	statusline: String[100];

  editor_msgfile,
  range_msgfile,
	compiler,
  exefile,
  {     pasfile,}
  {     temp_outfile, } {&CK12}
  valuefile,
{     ausgabenfile,
      eingabenfile,
      gadgetfile,
      myself,} {&CK12}
  startbat,
  fehlerfile,
	graphdat_file,
  graf_tempfile,
	kernprogramm_editorfile,
	kernprogramm_erweiterung_editorfile_Init,
	kernprogramm_erweiterung_editorfile_Ausgabe,
  editor_wrkfile,
  range_datfile,
	range_tempfile,
	range_sectempfile,
  range_wrkfile,
  {&&} range_wrkfilekop,
	range_messagefile,
  {     range_resfile,} {&CK12}

{ ƒnderung vom 14-06-93 durch S. Hild: Neue Datei "var_datfile" zur
  Speicherung der Daten ¸ber Variablen die in das Variablendefinitionsfenster
  eingegeben wurden (siehe "PakVar.PAS") }

  var_datfile,
  var_tempfile,
  var_msgfile,
  run_arrayfile, {&CK6: neuer Bezeichner fÅr Datei, aus der die Felddimensionen gelesen werden}
	run_varfile, {%PK2: Bezeichner f¸r Datei, aus der die Indizes der Felder ermittelt werden}
	run_initfile, {&CK28a: ErgÑnzung notwendig, da globale Variablen in KERNINIT.INC stehen}

{ ƒnderung vom 15-06-93 durch S. Hild: Valuehistory wird nun von PakMain
	erstellt - die Dateinamen f¸r vergangene Durchl‰ufe m¸ssen daher
	nun global werden, damit von jedem Programm aus zugegriffen
	werden kann. }

  values_1,
  values_2,
  values_3,
  values_4,
  dat_last,
	dat_1,
  dat_2,
  dat_3,
  dat_4,
  list_last,
  list_1,
  list_2,
  list_3,
  list_4,
  graf_1,
  graf_2,
	graf_3,

  { Auch Graphenliste muﬂ global werden: }

	{&CK4: Deklaration von run_varfile entfernt}

	{ ----- }

  HelpFileName,
  Mesfile: String[255];
  wartezeit: Integer;{Wartezeit f¸r den Compiler}

  {Wertzuweisung zwischen Variablen, deren Grî·e erst zur Laufzeit bekannt ist}
procedure Warnung(handle: Hwnd; Warn_id: Integer);
  {Frage f¸llt Messagedlg mit dem shortstring in zeile (Resource)}
function Frage(handle: HWnd; Titel, zeile: Integer): Integer;
  {Schraff_Brush liefert ein Handle auf einen Schraffur-Brush zur¸ck}
function Schraff_brush: HBrush;
  {IstVerzeichnis pr¸ft, ob das angeg. Verzeichnis existiert}
function IstVerzeichnis(Dir: PChar): Boolean;
	{filecopy kopiert eine Datei}
  (*PROCEDURE datei_kopieren(s, d: shortstring);*)
	{Check_extension pr¸ft, ob fname die Extension ext hat, h‰ngt sie evtl. ran}
function check_extension(fname: PChar; ext: shortstring): PChar;
  {Check_files pr¸ft, ob temp.pwk und temp.dwk vorhanden sind}
function check_files: Boolean;
  {Set_Kern_inaktiv schreibt 'Kern is terminated.' nach t.err}
procedure Writemessage(s: shortstring; n: Integer);{&CK:nur zu Testzwecken}
procedure Set_Kern_inaktiv;
  {Set_Kern_aktiv schreibt 'Kern is running.' nach t.err} {&CK7}
procedure Set_Kern_aktiv;
  {Kern_aktiv  pr¸ft, ob t.err den Text 'Kern is running' enthÑlt.} {&CK8}
function Kern_aktiv: Boolean;
  {VariablenBox f¸llt eine ComboBox mit den bekannten Variablen}
procedure VariablenBox(VariaBox: tCombobox);
{&CK2: Funktion 'trim' wird aus Unit 'msutils' Åbernommen und hier deshalb
		nicht mehr deklariert}
function convert_umlaute(l: shortstring): String;
procedure CallHilfe(Fenster: HWnd; Nummer: Integer);
function CheckFile(Filename: shortstring): Boolean;
function substitute_file(handle: Hwnd; s: shortstring): Boolean;
procedure no_file(handle: HWnd; s: shortstring);
function big(s: shortstring): String;
function loaddata(s: shortstring; var n: Word; var b: shortstring; var min, max: Real48): Boolean;
	{StatLineText schreibt einen shortstring in die Statuszeile}
procedure SetStatusLine(s: shortstring);
	{write_rangewrkfile schreibt den Workfile der Bereichsgrenzen}
//procedure write_rangewrkfile;
	{create_incfiles produziert KERNVARS/KERNARRY.INC aus Editor ohne RUN_NEU}
procedure CREATE_INCFILES;{&CK10:neue Prozedur}

procedure aendere_hauptmenue(menue: Byte);{&SB9: neu}

procedure temp_verzeichnis_leeren(alles_loeschen: Boolean);{&SB28: neu}
procedure temp_verzeichnis_loeschen;

function WindowsVersion: Integer;{&SB36: neu}

procedure datei_loeschen(dateiname: shortstring);{&SB117: neu}

function getinistring(inidatei, inistring, standardstring: String): String;{&SB121: neu}
procedure writeinistring(inidatei, inistring, setstring: String);
procedure initconst;
function checkstartwerte: Boolean;
function MergeCoreLists: TStringList;

implementation

uses pakmain, paksave, fdebug, elemente, pakmessx;

const
	max = 500;

type
	varlisttype = array[1..max] of String[40];

var
	varlist: ^varlisttype;{&CK13:jetzt Zeigertyp}

procedure aendere_hauptmenue(menue: Byte);
var
	maximiert, alt_projekt_laedt_gerade: Boolean;
	Zaehler: Integer;
begin
	if not laedt_gerade then
	begin
		with pakmaform do
		begin
			alt_projekt_laedt_gerade := projekt_laedt_gerade;
			if (pakmaform.activemdichild <> NIL) and (pakmaform.activemdichild.windowstate = wsmaximized) then
			begin
				projekt_laedt_gerade := True;
				pakmaform.activemdichild.windowstate := wsnormal;
				maximiert := True;
			end
			else maximiert := False;
			aktuelles_menue := menue;
			manimationselementeuebersicht.shortcut := 0;
			mebenenfenster.shortcut := 0;
			mtoolleiste.shortcut := 0;
			mSchieberSchalter.Enabled := False;
			mEditieren_gr.ShortCut := 0;
			mEditieren.ShortCut := 0;
			for Zaehler := 0 to Menu.Items.Count - 1 do Menu.Items.Delete(0);
			if entwicklungsmodus then
			begin
				mmodus_runtime.shortcut := 0;
				mbeenden_runtime.shortcut := 0;
				mneuzeichnen_runtime.shortcut := 0;
				mprogrammeditor_runtime.shortcut := 0;
				mkernprogrammerweiterung_runtime.shortcut := 0;
				mstartwerte_runtime.shortcut := 0;
				mbereichsgrenzen_runtime.shortcut := 0;
				mmodus.shortcut := shortcut(vk_f2, []);
				mbeenden.shortcut := shortcut(vk_f4, [ssalt]);
				mweitersuchen.shortcut := 0;
				mneuzeichnen.shortcut := 0;
				mprogrammeditor.shortcut := shortcut(vk_f5, []);
				mkernprogrammerweiterung.shortcut := shortcut(vk_f5, [ssctrl]);
				mstartwerte.shortcut := shortcut(vk_f6, []);
				mbereichsgrenzen.shortcut := shortcut(vk_f7, []);
				mnebeneinander.Enabled := True;
				mueberlappend.Enabled := True;
				mausgabefensterreihenfolgeaendern.Enabled := True;
				mausgabefensterreihenfolgewiederherstellen.Enabled := True;
				case menue of
					id_menue_standard:
					begin
						mausschneiden1.ShortCut := 0;
						mloeschen_ausgaben.Shortcut := 0;
						mausschneiden2.ShortCut := 0;
						mkopieren1.ShortCut := 0;
						mkopieren2.ShortCut := 0;
						meinfuegen1.ShortCut := 0;
						meinfuegen2.ShortCut := 0;
						mneuzeichnen.shortcut := 0;
						mweitersuchen.shortcut := 0;
						Menu.Items.Add(mDatei);
						Menu.Items.Add(mBearbeiten_Standard);
						Menu.Items.Add(mEingaben);
						Menu.Items.Add(mAusgaben_Standard);
						Menu.Items.Add(mProgLauf);
						Menu.Items.Add(mFenster);
						Menu.Items.Add(mHilfe);
					end;
					id_menue_editor:
					begin
						mausschneiden1.ShortCut := shortcut(Ord('X'), [ssctrl]);
						mloeschen_ausgaben.Shortcut := 0;
						mausschneiden2.ShortCut := 0;
						mkopieren1.ShortCut := shortcut(Ord('C'), [ssctrl]);
						mkopieren2.ShortCut := 0;
						meinfuegen1.ShortCut := shortcut(Ord('V'), [ssctrl]);
						meinfuegen2.ShortCut := 0;
						mneuzeichnen.shortcut := 0;
						mweitersuchen.shortcut := shortcut(vk_f3, []);
						Menu.Items.Add(mDatei);
						Menu.Items.Add(mBearbeiten_Editor);
						Menu.Items.Add(mOptionen_Editor);
						Menu.Items.Add(mEingaben);
						Menu.Items.Add(mAusgaben_Standard);
						Menu.Items.Add(mProgLauf);
						Menu.Items.Add(mFenster);
						Menu.Items.Add(mHilfe);
					end;
					id_menue_range:
					begin
						mausschneiden1.ShortCut := 0;
						mloeschen_ausgaben.Shortcut := 0;
						mausschneiden2.ShortCut := 0;
						mkopieren1.ShortCut := 0;
						mkopieren2.ShortCut := 0;
						meinfuegen1.ShortCut := 0;
						meinfuegen2.ShortCut := 0;
						mneuzeichnen.shortcut := 0;
						mweitersuchen.shortcut := 0;
						Menu.Items.Add(mDatei);
						Menu.Items.Add(mBearbeiten_RangeVars);
						Menu.Items.Add(mOptionen_RangeVars);
						Menu.Items.Add(mEingaben);
						Menu.Items.Add(mAusgaben_Standard);
						Menu.Items.Add(mProgLauf);
						Menu.Items.Add(mFenster);
						Menu.Items.Add(mHilfe);
					end;
					id_menue_ausgaben:
					begin
						mausschneiden1.ShortCut := 0;
						mloeschen_ausgaben.Shortcut := shortcut(VK_DELETE, []);
						mausschneiden2.ShortCut := shortcut(Ord('X'), [ssctrl]);
						mkopieren1.ShortCut := 0;
						mkopieren2.ShortCut := shortcut(Ord('C'), [ssctrl]);
						meinfuegen1.ShortCut := 0;
						meinfuegen2.ShortCut := shortcut(Ord('V'), [ssctrl]);
						mneuzeichnen.shortcut := shortcut(vk_f3, []);
						mEditieren_gr.ShortCut := shortcut(Ord('E'), [ssctrl]);
						mEditieren.ShortCut := shortcut(Ord('E'), [ssctrl, ssshift]);
						manimationselementeuebersicht.shortcut := shortcut(vk_f8, []);
						mtoolleiste.shortcut := shortcut(vk_f8, [ssctrl]);
						mSchieberSchalter.Enabled := True;
						mebenenfenster.shortcut := shortcut(vk_f4, []);
						Menu.Items.Add(mDatei);
						Menu.Items.Add(mBearbeiten_Ausgaben);
						Menu.Items.Add(mEingaben);
						Menu.Items.Add(mAusgaben_Ausgaben);
						Menu.Items.Add(mAnimation_Ausgaben);
						Menu.Items.Add(mVerbinden_Ausgaben);
						Menu.Items.Add(mProgLauf);
						Menu.Items.Add(mFenster);
						Menu.Items.Add(mEbenen);
						Menu.Items.Add(mHilfe);
					end;
					id_menue_vars:
					begin
						mausschneiden1.ShortCut := 0;
						mloeschen_ausgaben.Shortcut := 0;
						mausschneiden2.ShortCut := 0;
						mkopieren1.ShortCut := 0;
						mkopieren2.ShortCut := 0;
						meinfuegen1.ShortCut := 0;
						meinfuegen2.ShortCut := 0;
						mneuzeichnen.shortcut := 0;
						mweitersuchen.shortcut := 0;
						Menu.Items.Add(mDatei);
						Menu.Items.Add(mBearbeiten_Standard);
						Menu.Items.Add(mEingaben);
						Menu.Items.Add(mAusgaben_Standard);
						Menu.Items.Add(mProgLauf);
						Menu.Items.Add(mFenster);
						Menu.Items.Add(mHilfe);
					end;
				end;
			end
			else
			begin
				mmodus.shortcut := 0;
				mbeenden.shortcut := 0;
				mneuzeichnen.shortcut := 0;
				mprogrammeditor.shortcut := 0;
				mkernprogrammerweiterung.shortcut := 0;
				mstartwerte.shortcut := 0;
				mbereichsgrenzen.shortcut := 0;
				mnebeneinander.Enabled := False;
				mueberlappend.Enabled := False;
				mausgabefensterreihenfolgeaendern.Enabled := False;
				mausgabefensterreihenfolgewiederherstellen.Enabled := False;

				mmodus_runtime.shortcut := shortcut(vk_f2, []);
				mbeenden_runtime.shortcut := shortcut(vk_f4, [ssalt]);
				mneuzeichnen_runtime.shortcut := shortcut(vk_f3, []);
				mprogrammeditor_runtime.shortcut := shortcut(vk_f5, []);
				mkernprogrammerweiterung_runtime.shortcut := shortcut(vk_f5, [ssctrl]);
				mstartwerte_runtime.shortcut := shortcut(vk_f6, []);
				mbereichsgrenzen_runtime.shortcut := shortcut(vk_f7, []);
				case menue of
					id_menue_standard, id_menue_editor, id_menue_range, id_menue_vars:
					begin
						Menu.Items.Add(mDatei_Runtime);
						Menu.Items.Add(mBearbeiten_Standard_Runtime);
						Menu.Items.Add(mEingaben_Runtime);
						Menu.Items.Add(mProgLauf);
						Menu.Items.Add(mFenster);
						Menu.Items.Add(mHilfe);
					end;
					id_menue_ausgaben:
					begin
						mneuzeichnen_runtime.shortcut := shortcut(vk_f3, []);
						mebenenfenster.shortcut := shortcut(vk_f4, []);
						mEditieren.ShortCut := shortcut(Ord('E'), [ssctrl, ssshift]);
						Menu.Items.Add(mDatei_Runtime);
						Menu.Items.Add(mBearbeiten_Ausgaben_Runtime);
						Menu.Items.Add(mEingaben_Runtime);
						Menu.Items.Add(mAusgaben_Ausgaben_Runtime);
						Menu.Items.Add(mProgLauf);
						Menu.Items.Add(mFenster);
						Menu.Items.Add(mEbenen);
						Menu.Items.Add(mHilfe);
					end;
				end;
			end;

			if repro then with pakmaform do
				{&SB118: neu}
				begin
					mbearbeiten_standard.Enabled := False;
					mbearbeiten_editor.Enabled := False;
					mbearbeiten_rangevars.Enabled := False;
					mbearbeiten_ausgaben.Enabled := False;
					moptionen_editor.Enabled := False;
					moptionen_rangevars.Enabled := False;
					meingaben.Enabled := False;
					mausgaben_standard.Enabled := False;
					mausgaben_ausgaben.Enabled := False;
					manimation_ausgaben.Enabled := False;
					mverbinden_ausgaben.Enabled := False;
					mstart_original.Enabled := False;
					mstart_modell.Enabled := False;
					mneu.Enabled := False;
					mspeichern.Enabled := False;
					mspeichernunter.Enabled := False;
					mmodulspeichern.Enabled := False;
					mmodulladen.Enabled := False;
					mebenen.Enabled := False;
				end;
			if maximiert then pakmaform.activemdichild.windowstate := wsmaximized;
			projekt_laedt_gerade := alt_projekt_laedt_gerade;
		end;
	end;
end;

procedure InitConst;
var
	c: Integer;
begin{InitConst}
	roll := True;
	auto_call := False;
	for c := 0 to 4 do draw[c] := True;

	editor_msgfile := td + '\editor.msg';
	range_msgfile := td + '\range.msg';
	var_msgfile := td + '\var.msg';

	//  compiler         :=pd + '\run_neu.exe';

	exefile := td + '\kern.exe';
{ pasfile          :=td + '\kernprg.inc';

	ausgabenfile     :=td + '\temp.out';
	eingabenfile     :=td + '\temp.inp';
	gadgetfile       :=td + '\temp.gad';} {&CK12}
	startbat := td + '\tpcstart.bat';
	fehlerfile := td + '\t.err';

	kernprogramm_editorfile := td + '\temp.pkp';
	kernprogramm_erweiterung_editorfile_Init := td + '\tempXI.pkp';
	kernprogramm_erweiterung_editorfile_Ausgabe := td + '\tempXA.pkp';
	editor_wrkfile := td + '\temp.pwk';
	range_datfile := td + '\temp.dat';
	range_tempfile := td + '\range.tmp';
	range_sectempfile := td + '\range.2tp';
	range_wrkfile := td + '\temp.dwk';
{ Kopie von temp.dwk f¸r Neuzeichnen in temp.dw2
												ƒnderung 3.3.93 von H.Reichelt/C.Nieke }
	range_wrkfilekop := td + '\temp.dw2';{&&: diese Zeile ist neu}
	range_messagefile := td + '\range.msg';
	{ range_resfile:=td + '\range.rst';} {&CK12}

	var_datfile := td + '\var.dat';
	var_msgfile := td + '\var.msg';
	var_tempfile := td + '\var.tmp';
	run_arrayfile := td + '\kernarry.inc';{&CK6: neuer Bezeichner fÅr Datei, aus der die Felddimensionen gelesen werden}
{ run_pasfile:=td + '\kernprg.inc';
	run_startfile:= td + '\kernstaw.inc';  {&CK12}
	run_initfile := td + '\kerninit.inc';{&CK28b:neue Zeile}
	run_varfile := td + '\kernvars.inc';{&CK11 :neue Zeile}

	{ temp_outfile:=td + '\temp.out';} {&CK12}
	valuefile := td + '\values';
	graphdat_file := td + '\graf.dat';
	graf_tempfile := td + '\graf.tmp';
	HelpFileName := pd + '\pakhlp.hlp';

	Mesfile := td + '\MESTMP';

	values_1 := td + '\val_1';
	values_2 := td + '\val_2';
	values_3 := td + '\val_3';
	values_4 := td + '\val_4';
	dat_last := td + '\dat_lst';
	dat_1 := td + '\dat_1';
	dat_2 := td + '\dat_2';
	dat_3 := td + '\dat_3';
	dat_4 := td + '\dat_4';
	list_last := td + '\lst_lst';
	list_1 := td + '\lst_1';
	list_2 := td + '\lst_2';
	list_3 := td + '\lst_3';
	list_4 := td + '\lst_4';
	graf_1 := td + '\graf_1';
	graf_2 := td + '\graf_2';
	graf_3 := td + '\graf_3';
	{&CK4: Definition von run_varfile entfernt}
	{%PK2: run_varfile wieder eingef¸gt, wird jetzt in Pakobj verwendet}
	run_varfile := td + '\kernvars.inc';{zu deklarierende Variablen} {&CK8}
	closeall := False;
	projekt_daten.kern_compiliert := id_nicht_compiliert;
end;{InitConst}

(*procedure write_rangewrkfile;{&SB90: alte Routine durch neue aus Pakrange ersetzt}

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
    Assign(Source, editor_wrkfile);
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
      Close(Source);
    end;

    Assign(Source, var_datfile);
    {$I-} reset(Source);{$I+}
    if ioresult = 0 then
    begin
      p := 0;
      repeat
        repeat 
          INC(p)
        until (s[p] in ['A'..'z']) or (p > length(s));
        if (s[p] in ['A'..'z']) and not ((s[p] in ['e', 'E']) and (s[p - 1] in ['0' .. '9']) and  (s[p + 1] in ['0' .. '9', '+', '-'])) then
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
      Close(Source);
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
                  5: str(exp(a2 * ln(a1)): 5: 8,s);
                  6: str(a1 * a2: 5: 8,s);
                  7: str(a1 / a2: 5: 8,s);
                  8: str(a1 + a2: 5: 8,s);
                  9: str(a1 - a2: 5: 8,s);
                end;
            end 
            else
            begin
              val(trim(COPY(s, p + length(order[c]), length(s))), a1, err);
              error := err <> 0;
              if not error then case c of
                  1: str(sin(a1): 5: 8,s);
                  2: str(cos(a1): 5: 8,s);
                  3: str(sin(a1) / cos(a1): 5: 8,s);
                  4: str(ln(a1): 5: 8,s);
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
  line, astr1, astr2: shortstring;
  n: array[1..3] of String[40];{&CK6:neue Deklaration}
  curr: Integer;{&CK6:neue Deklaration}
begin{write_wrkfile}
	Assign(Source, range_datfile);
  {$i-}
	reset(Source);
	{$i+}
  if ioresult = 0 then
  begin
    for c := 1 to 3 do readln(Source, n[c]);{&CK6:geÑndert}
    readln(Source, line);{&CK6:geÑndert}
    val(line, curr, c);{&CK6:neue Zeile}
		Assign(dest, range_wrkfile);
    rewrite(dest);
    if curr <> 0 then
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
						line := COPY(line, 1,2 * entry) + astr1 + astr2 + COPY(line, 4 * entry + 1,entry);
						writeln(dest, line);
					end;
				end;
		end;
		Close(Source);
		Close(dest);
	end;
end;*)


procedure SetStatusLine(s: shortstring);
begin{statlinetext}
  StatusLine := s;
  (*!  postmessage(application^.mainwindow^.handle,pm_drawstatusline,0,0); !*)
end;{statlinetext}


function big(s: shortstring): String;
var 
  c: Integer;
begin
  for c := 1 to length(s) do s[c] := UpCase(s[c]);
  big := s;
end;

{&&}
{ %B3 Function ¥LoadData¥ umgeschrieben damit ReferenzVariable
	in den Bereichsgrenzen aktiv wird und noch einiges mehr. Bei dieser Routine
   ist Vorsicht geboten !!!}

function loaddata(s: shortstring; var n: Word; var b: shortstring; var min, max: Real48): Boolean;
var 
  Source: Text;
  { HRefer1                : HWnd;  }
  line, vname, refname: shortstring;
  vnallname: array[1..Variable_MaxAnzahl + 1] of shortstring;{&CK14:LÑnge ENTRY reicht!}
  min_all, max_all: array[1..Variable_MaxAnzahl + 1] of Real48;{&CK15:jeweils Variable_MaxAnzahl+1}
  err, c: Integer;
begin
  if (s = konst) or (s = '') then
	begin
		loaddata := true;
		n := 0;
		b := '';
		min := -1;
		max := 1;
	end
	else
	begin
		if pos('=', s) > 0 then s := COPY(s, 1,pos('=', s) - 1);
		s := big(trim(s));
		{ hrefer1:=getactivewindow;}
		{ Get data of variable }
		assignfile(Source, range_wrkfile);
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			line := '';
			vname := '';
			for c := 1 to Variable_MaxAnzahl do
			begin
				vnallname[c] := '';
			end;{&CK5:TVariabmax statt 20}
			n := 0;
			min := -1;
			max := 1;
			b := '';
			while (not EOF(Source)) do
			begin
				readln(Source, line);
				vname := COPY(line, 1,entry);
				refname := COPY(line, entry + 1,entry);
				if pos('=', vname) > 0 then vname := COPY(line, 1,pos('=', vname) - 1);
				vname := big(trim(vname));
				refname := big(trim(refname));
				INC(n);
				vnallname[n] := vname;
				val(trim(COPY(line, 2 * entry + 1,entry)), min_all[n], err);
				val(trim(COPY(line, 3 * entry + 1,entry)), max_all[n], err);
			end;
			n:=0;
			vname:='';
			reset(Source);
			while (not EOF(Source)) and (vname <> s) do
			begin
				readln(Source, line);
				vname := COPY(line, 1,entry);
				refname := COPY(line, entry + 1,entry);
				if pos('=', vname) > 0 then vname := COPY(line, 1,pos('=', vname) - 1);
				vname := big(trim(vname));
				refname := big(trim(refname));
				INC(n);
			end;
			if (vname = s) and (n > 0) then
			{&CK-:n>0}
			begin
			 if (refname = '') then
				begin
					loaddata := True;
					b := COPY(line, 4 * entry, entry);
					min := min_all[n];
					max := max_all[n];
					DEC(n);
				end
				else
				{ refname ist nicht leer }
				begin
					c := 0;
					repeat
						Inc(c);
						if (vnallname[c] = refname) then
						begin
							loaddata := True;
							b := COPY(line, 4 * entry, entry);
							min := min_all[c];
							max := max_all[c];
						end;
					until (vnallname[c] = refname) or (c >= Variable_MaxAnzahl);{&CK5:TVariabmax statt 20}
{            if (vnallname[c]<>refname) then
							messagedlg(getactivewindow,'Referenz so nicht mˆglich','Falsches Zeichen !',
							mb_IconStop+mb_TaskModal+mb_Ok);}
					DEC(n);
				end;
			end
			else
			begin
				loaddata := False;
				n := 0;
				min := -1;
				max := 1;
				b := '';
			end;
			closefile(Source);
		end
		else
		begin
			b := '';
			min := -1;
			max := 1;
			loaddata := False;
		end;
		if min = max then
		begin
			min := -1;
			max := 1;
		end;

		{&&}{ Get no of variable } {%B Was soll das ?????? dat_last ist leider
																 schlecht dokumentiert}
		assignfile(Source, dat_last);
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			line := '';
			vname := '';
			n := 0;
			while (not EOF(Source)) and (vname <> s) do
			begin
				readln(Source, line);
				vname := COPY(line, 1,entry);
				if pos('=', vname) > 0 then vname := COPY(line, 1,pos('=', vname) - 1);
				vname := big(trim(vname));
				INC(n);
			end;
			if vname = s then DEC(n)
			else n := 0;
			closefile(Source);
		end;
		{&&}{%B Die Position der aktuellen Y-Achse `n` muﬂ aus dem range_wrkfilekop
					entnommen werden, da mˆglicherweise die Anzahl der Variablen
					im BereichsgrenzenEditor ge‰ndert wurde. Ist dies nicht der Fall,
					so sind die Files range_wrkfile und range_wrkfilekop sowieso
					identisch; bez¸glich der Anzahl der Variablen nat¸rlich nur. Alles
					klar ?}
		assignfile(Source, range_wrkfilekop);
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			line := '';
			vname := '';
			n := 0;
			while (not EOF(Source)) and (vname <> s) do
			begin
				readln(Source, line);
				vname := COPY(line, 1,entry);
				if pos('=', vname) > 0 then vname := COPY(line, 1,pos('=', vname) - 1);
				vname := big(trim(vname));
				INC(n);
			end;
			if vname = s then
			begin
				{loaddata:=true;}
				DEC(n);
			end
			else n := 0;
			closefile(Source);
		end;
		{%B}
	end;
end;



{WARNUNG gibt eine Meldung aus dem Stringtable in einer Messagedlg aus}
procedure Warnung(handle: Hwnd; Warn_id: Integer);
var
	meldung: array[0..255] of Char;
begin{Warnung}
  messagebeep(0);
  if loadstring(Hinstance, warn_id, meldung, 255) = 0 then Strpcopy(meldung, {$ifdef fra}'Relation ‡ message d''alerte non-existant!'
      {$else}{$ifdef usa}'Relation to non-existing Warning Message!'
      {$else}'Bezug auf nicht existierende Warnmeldung !'{$endif}{$endif});
(*!  bwccmessagedlg(handle,meldung,{$ifdef fra}'Attention'{$else}{$ifdef usa}'Warning'{$else}'Warnung'{$endif}{$endif}
  ,mb_ok or mb_iconexclamation); !*)
end;{Warnung}

function Frage(handle: HWnd; Titel, zeile: Integer): Integer;
var 
  titelstring,
  zeilestring: array[0..255] of Char;
begin{Meldung}
  messagebeep(0);
  if (loadstring(Hinstance, titel, titelstring, 255) = 0) or (loadstring(Hinstance, zeile, zeilestring, 255) = 0) then Strpcopy(zeilestring, {$ifdef fra}
      'Relation ‡ message d''alerte non-existant!'{$else}{$ifdef usa}
      'Relation to non-existing Warning Message!'{$else}
      'Bezug auf nicht existierende Warnmeldung!'{$endif}{$endif});
  (*! Frage :=bwccmessagedlg(handle,zeilestring,titelstring,mb_okcancel or mb_iconquestion); !*)
end;{Meldung}

function Schraff_brush: HBrush;
var 
  PinselStruc: TLogBrush;
begin{Schraff_brush}
  with PinselStruc do 
  begin
    lbstyle := bs_hatched;
    lbColor := RGB(0,0,0);
    lbHatch := hs_bdiagonal;
  end;
  Schraff_brush := createBrushIndirect(PinselStruc);
end;{Schraff_brush}

function IstVerzeichnis(Dir: PChar): Boolean;
var 
  Suche: TSearchRec;
begin{IstVerzeichnis}
  findfirst(Dir, faDirectory, suche);
  if ioresult = 0 then IstVerzeichnis := True 
  else IstVerzeichnis := False;
  findclose(suche);
end;{IstVerzeichnis}

(*PROCEDURE datei_kopieren(s, d: shortstring);
VAR source, dest: file;
    r_gelesen, r_geschrieben: word;
    rw_mode: word;                      {&CK29a:neue Variable}
    puffer: ARRAY[1..2048] OF byte;
BEGIN
	rw_mode:=filemode;                    {&CK29b:neue Zeile}
  filemode:=0 {reset=readonly};         {&CK29c:neue Zeile}
  assignfile(source, s);
  {$I-} reset(source, 1); {$I+}
  IF ioresult=0 THEN
  BEGIN
    assignfile(dest, d);
    {$I-} rewrite(dest, 1); {$I+}
    REPEAT
{      blockread(source, puffer, sizeof(Puffer), r_gelesen);
      blockwrite(dest, puffer, r_gelesen, r_geschrieben); !}
    UNTIL (r_gelesen=0) OR (r_gelesen<>r_geschrieben);
    closefile(source);
    closefile(dest);
  END;
  filemode:=rw_mode;                    {&CK29d:neue Zeile}
END;*)

function check_extension(fname: PChar; ext: shortstring): PChar;
var 
  s: shortstring;
  ps: array[0..80] of Char;
begin
  s := StrPas(fname);
  if pos('.', s) > 0 then s := COPY(s, 1,pos('.', s)) + ext
  else s := s + '.' + ext;
  StrPCopy(ps, s);
  check_extension := ps;
end;


function check_files: Boolean;
var 
  check: Text;
  h: Boolean;
begin
  assignfile(check, td + '\temp.pwk');
  {$I-} reset(check);{$I+}
  h := ioresult = 0;
  if h then
  begin
    closefile(check);
    assignfile(check, td + '\temp.dwk');
    {$I-} reset(check);{$I+}
    h := ioresult = 0;
    if h then closefile(check);
  end;
  check_files := h;
end;

procedure Writemessage(s: shortstring; n: Integer);{&CK:nur zu Testzwecken}
var 
  efile: Text;
begin
  assignfile(efile, td + '\t.err');
  rewrite(efile);
  writeln(efile, 'Warnung: ', s, #13, #10, n);
  closefile(efile)
end;

procedure Set_Kern_aktiv;{&CK7:neue Prozedur}
var 
  efile: Text;
begin
  assignfile(efile, td + '\t.err');
  rewrite(efile);
  writeln(efile, 'Kern is running.');
  closefile(efile)
end;

procedure Set_Kern_inaktiv;{&CK9:neue Prozedur}
var 
  efile: Text;
begin
(*  assignfile(efile, td + '\t.err');
	rewrite(efile);
	writeln(efile, 'Kern is terminated.');
  closefile(efile)*)
end;

function Kern_aktiv: Boolean;{&CK8:neue Funktion}
var 
  check: Text;
  h: Boolean;
  msg: shortstring;
begin
  assignfile(check, td + '\t.err');
  {$I-} reset(check);{$I+}
  h := (ioresult = 0);
  if h then
  begin
    readln(check, msg);
    h := (pos('Kern is running', msg) > 0);
    closefile(check);
  end;
  { IF h THEN Set_Kern_inaktiv;   {&CK9:Vorschlag!!!}
  Kern_aktiv := h;
end;

procedure VariablenBox(VariaBox: tCombobox);
var 
  _text: PChar;
  line, varname, tempstring: String;
  Source: Text;
  err, c: Word;
  i: Integer;
begin{VariablenBox}
  variabox.items.Clear;
  assignfile(Source, range_wrkfile);
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then
  begin
    readln(Source, line);
    c := 0;
    while not EOF(Source) do
    begin{ Datei lesen }
      readln(Source, line);
      varname := trim((COPY(line, 1,entry)));{&CK24:nicht entry+1, sondern nur 20 Zeichen!}
      Variabox.items.add(varname);
      inc(c);
    end;{ Datei lesen }
    closefile(Source);
  end;
  {  Variabox.itemindex:=0;}
end;{VariablenBox}

{&CK2: Hier befand sich die Funktion 'trim', die aber in identischem Code aus
       der Unit 'msutils' Åbernommen werden kann. Daher gelîscht.}

function convert_umlaute(l: shortstring): String;
var 
  str: Boolean;
  c: Integer;
begin
  str := False;{&SB41: neu}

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
        '%', '$', '?': l[c] := ' ';{&CK11:neue Zeile}
      end;
		end;
    if l[c] = #39 then str := not str;
  until c >= length(l);
  convert_umlaute := l;
end;

procedure CallHilfe(Fenster: HWnd; Nummer: Integer);
var 
  Helpfile: array[0..255] of Char;
begin{CallHilfe}
  strpcopy(Helpfile, Helpfilename);
  WinHelp(Fenster, Helpfile, Help_Context, Nummer);
end;{CallHilfe}

function CheckFile(Filename: shortstring): Boolean;
var 
  datei: file;
  fehler: Longint;
begin
  assignfile(datei, filename);
  {$i-}
  reset(datei);
  {$i+}
  fehler := ioresult;
  if fehler = 0 then
  begin
    checkfile := True;
    closefile(datei);
  end
  else if fehler = 5 then checkfile := True
	else checkfile := False;
end;{CheckFile}

function substitute_file(handle: Hwnd; s: shortstring): Boolean;
var 
  str: array[0..100] of Char;
begin
  s := {$ifdef fra}'Fichier '{$else}{$ifdef usa}'File '{$else}'Die Datei '{$endif}{$endif} + s + {$ifdef fra}' existe dÈj‡! Doit-il Ítre remplacÈ?'
    {$else}{$ifdef usa}' allready exists! Overwrite?'
    {$else}' existiert bereits! Soll Sie ersetzt werden?'{$endif}{$endif};
  substitute_file := Messagedlg(s, mtConfirmation, [mbYes, mbNo], 0) = idYes;
end;

procedure no_file(handle: HWnd; s: shortstring);
var 
  str: array[0..100] of Char;
begin
  s := {$ifdef fra}'Fichier '{$else}
    {$ifdef usa}'File '{$else}'Die Datei '{$endif}{$endif} + s + {$ifdef usa}' ne peut pas Ítre ouvert!'
    {$else}{$ifdef usa}' can¥t be opened!'
    {$else}' kann nicht geˆffnet werden!'{$endif}{$endif};
  Messagedlg(s, mtError, [mbOK], 0);
end;



{&CK10:Anfang des eingefÅgten Blocks}
{&CK13:im gesamten CK10-Block (also in der ganzen Datei) varlisttype in varlisttype^ geÑndert}
{------------Erzeugen der INC-Files wie in RUN_NEU---------------}

const
  entry_vars = 40;

var
  var_to_varfile: Boolean;

var 
  Source, dest, vardest, arraydest: Text;
  line: shortstring;
  arraysize: array[1..max] of Integer;
  methode,
  isproc,
  beginset: Boolean;

procedure clear_list;
var 
  c: Integer;
begin
  for c := 1 to max do varlist^[c] := '';
end;

function trim(s: shortstring): String;
begin
  while (s[1] = ' ') and (length(s) > 0) do s := COPY(s, 2,length(s) - 1);
  while (s[length(s)] = ' ') and (length(s) > 0) do s := COPY(s, 1,length(s) - 1);
  trim := s;
end;

procedure add_var(Name: shortstring; size: Integer);
var 
	c: Integer;
begin
  c := 1;
  repeat 
    INC(c)
  until (varlist^[c] = '') or (c = max);{&SB23d: ge‰ndert}
  varlist^[c] := trim(Name);
  arraysize[c] := size;
end;

procedure del_var(s: Integer; var Name);
var 
  c: Integer;
  vname: shortstring;
begin
  vname := trim(shortstring(Name));
  if vname[length(vname)] in ['$', '%', '?'] then Delete(vname, length(vname), 1);
  for c := s to max do if (varlist^[c] = vname) or (varlist^[c] = vname + '$') or (varlist^[c] = vname + '%') then varlist^[c] := '-'
  else if (varlist^[c] = vname + '?') then shortstring(Name) := '-';
end;

function is_auto(Name: shortstring): Boolean;
begin
  is_auto := Name[length(Name)] = '?';
end;

function is_string(Name: String): Boolean;
begin
  is_string := Name[length(Name)] = '$';
end;

function is_integer(Name: shortstring): Boolean;
begin
  is_integer := Name[length(Name)] = '%';
end;

function is_del(s: shortstring): Boolean;
begin
  is_del := s = '-';
end;

function is_empty(s: shortstring): Boolean;
begin
  is_empty := s = '';
end;

function is_real(s: shortstring): Boolean;
begin
  is_real := (not is_integer(s)) and (not is_string(s)) and (not is_auto(s));
end;

function is_function(s: shortstring): Boolean;
begin
  is_function := pos('function ', s) > 0;
end;

function is_procedure(s: shortstring): Boolean;
begin
  is_procedure := pos('procedure ', s) > 0;
end;

function is_newblock(s: shortstring): Boolean;
begin
  is_newblock := is_function(s) or is_procedure(s);
end;

procedure check_double;
var 
  c: Integer;
begin
  for c := 1 to max do if (not is_empty(varlist^[c])) and (not is_del(varlist^[c])) then del_var(c + 1, varlist^[c]);
end;

function n_of_reals: Integer;
var 
  c, nr: Integer;
begin
  nr := 0;
  for c := 1 to max do if (not is_empty(varlist^[c])) and (not is_del(varlist^[c])) and is_real(varlist^[c]) then INC(nr);
  n_of_reals := nr;
end;

function n_of_strings: Integer;
var 
  c, ns: Integer;
begin
  ns := 0;
  for c := 1 to max do if (not is_empty(varlist^[c])) and (not is_del(varlist^[c])) and is_string(varlist^[c]) then INC(ns);
  n_of_strings := ns;
end;

function n_of_integers: Integer;
var 
  c, ns: Integer;
begin
  ns := 0;
  for c := 1 to max do if (not is_empty(varlist^[c])) and (not is_del(varlist^[c])) and is_integer(varlist^[c]) then INC(ns);
  n_of_integers := ns;
end;

procedure check_for_assignfilement(l: shortstring);
var 
  p, q: Integer;
  rest: shortstring;
begin
  rest := l;
  repeat
    p := pos(rest, ';');
    if p = 0 then p := length(rest);
    l := copy(rest, 1,p - 1);
    Delete(rest, 1,p);
    p := pos(':=', l);
    if p > 0 then 
    begin
      l := trim(COPY(l, 1, p - 1));
      if pos('[', l) = 0 then
      begin
        p := length(l);
        while (l[p] <> ' ') and (p > 0) do DEC(p);
        l := COPY(l, p, length(l) - p + 1);
				add_var(l, 1);
      end;
    end;
  until rest = '';
end;

function expand_arraydefinition(l: shortstring): String;
{z.B.  dim aa[30,2], bb%[5..15], cc$[30] of 5;
			 -> VAR aa:ARRAY[0..30,0..2] of real48; bb:ARRAY[5..15] of INTEGER; cc:ARRAY[0..30] OF string[5];}
var
	neu: shortstring;
	p, p2, s: Integer;
	e0, e1, err, elementzahl: Integer;
	Name, typ: shortstring;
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
			typ := 'shortstring';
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

function expand_vardefinition(l: shortstring): String;
  {z.B. VAR aa:ARRAY[0..30,0..2] of real48; bb:ARRAY[5..15] of INTEGER; cc:ARRAY[0..30] OF string[5];}
var 
  p, p2, s: Integer;
  e0, e1, err, elementzahl: Integer;
  namen: shortstring;
begin
  expand_vardefinition := l;{Die Funktion fÅhrt nur Seiteneffekte aus}
  l := trim(l);
	if copy(l, 8,4) <> 'var ' then exit;
  Delete(l, 1,11);
  repeat
    p := pos(':', l);
    namen := copy(l, 1,p - 1);
    l := trim(copy(l, p + 1,length(l)));
    if copy(l, 1,5) = 'array' then 
    begin
      p := pos('[', l);
      Delete(l, 1,p);
      elementzahl := 1;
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
      add_var(namen + '?', elementzahl);
    end;
    p := pos(';', l);
    Delete(l, 1,p);
  until p = 0;
end;

procedure expand_headerdefinition(l: shortstring);
var 
  l_: shortstring;
  p, s, c: Integer;
begin
  if is_newblock(l) then
	begin
		var_to_varfile := False;
		if is_function(l) then
    begin
      p := pos('function ', l) + 9;
      s := pos(' ', copy(l, p, length(l)));
			add_var(copy(l, p, s - p) + '?', 1);
    end;
  end;
end;

function del_marker(l: shortstring): String;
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

function arrayanzahl(vname: shortstring): String;
var 
  c: Integer;
  s: shortstring;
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

procedure create_definition;
var 
  c: Integer;
  First: Boolean;
begin
  if n_of_reals + n_of_strings + n_of_integers > 0 then
  begin
    writeln(vardest, '{P   0}var');
    First := True;
    for c := 1 to max do if not (is_empty(varlist^[c]) or is_del(varlist^[c])) and is_real(varlist^[c]) then
      begin
        if not First then writeln(vardest, ',');
        First := False;
        Write(vardest, '{P   0}' + convert_umlaute(varlist^[c]));
      end;
    if n_of_reals > 0 then writeln(vardest, ':real;');
    First := True;
    for c := 1 to max do if not (is_empty(varlist^[c]) or is_del(varlist^[c])) and is_string(varlist^[c]) then
      begin
        if not First then writeln(vardest, ',');
        First := False;
				Write(vardest, '{P   0}' + convert_umlaute(COPY(varlist^[c], 1,length(varlist^[c]) - 1)));
      end;
    if n_of_strings > 0 then writeln(vardest, ':string;');
		First := True;
    for c := 1 to max do if not (is_empty(varlist^[c]) or is_del(varlist^[c])) and is_integer(varlist^[c]) then
      begin
        if not First then writeln(vardest, ',');
				First := False;
        Write(vardest, '{P   0}' + convert_umlaute(COPY(varlist^[c], 1,length(varlist^[c]) - 1)));
      end;
    if n_of_integers > 0 then writeln(vardest, ':integer;');
  end;
end;

procedure create_output(var f: Text; l: shortstring; language: Byte);{&VU16}
var 
  Source: Text;
  line, cstr: shortstring;
  p, s, e, c, BracketOpen: Integer;
  varname: shortstring;
begin
  case language of {&VU16}
    1: {englisch}
      l := ',' + trim(COPY(l, pos(outmarker_e, l) + length(outmarker_e), length(l)));
		2: {deutsch}
			l := ',' + trim(COPY(l, pos(outmarker_d, l) + length(outmarker_d), length(l)));
		3: {franzoesische}
			l := ',' + trim(COPY(l, pos(outmarker_f, l) + length(outmarker_f), length(l)));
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
	assignfile(arraydest, run_arrayfile);
	{$I-} reset(Source);{$I+}
	if ioresult = 0 then
	begin
		rewrite(arraydest);
		readln(Source, line);
		c := 0;
		while not EOF(Source) do
		begin
			INC(c);
			str(c: 1,cstr);
			readln(Source, line);
			varname := trim(COPY(line, 1, entry));
			p := pos('%', varname);
			if p > 0 then Delete(varname, p, 1);
			if pos('=', varname) > 0 then varname := 'ausg_wert'
			else if pos(',' + varname + ',', l) = 0 then varname := 'ausg_wert';
			if length(cstr) = 1 then cstr := cstr + ' ';
			writeln(arraydest, 'f' + cstr + ': array[1..' + arrayanzahl(varname) + '] of real;');
		end;
		closefile(Source);
		closefile(arraydest);
	end;
end;

procedure Read_startfile;
var
	Source, dest, tmp: Text;
	line, wert: shortstring;
	t: Integer;
  function klein(a: shortstring): String;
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
    while not EOF(Source) do
    begin
      readln(Source, line);
      if trim(line) <> '' then
      begin
        if pos('[', copy(line, 1, entry_vars)) = 0 then add_var(klein(convert_umlaute(trim(COPY(line, 1, entry_vars)))), 1);
        for t := 1 to entry_vars do if line[t] in ['%', '$', '?'] then line[t] := ' ';
      end;
    end;
    closefile(Source);
  end;
end;

procedure create_incfiles;
var
	VHandle: THandle;{&CK13}
	pz: Word;
begin
	VHandle := Globalalloc(GHND, sizeof(varlisttype));{&CK13}
	if VHandle <> 0 then
	begin{&CK13}
		Varlist := GlobalLock(Globalalloc(GHND, sizeof(varlisttype)));{&CK13}
		var_to_varfile := True;
		assignfile(Source, editor_wrkfile);
		assignfile(vardest, run_varfile);
		assignfile(arraydest, run_arrayfile);
		reset(Source);
		rewrite(vardest);
		writeln(vardest, '{P   0}var end_of_locals:boolean;');{&CK27a:neue Zeile}
		rewrite(arraydest);
		closefile(arraydest);
		clear_list;
		Read_Startfile;
		while not EOF(Source) do
		begin
			readln(Source, line);
			line := COPY(line, 8,length(line));
			check_for_assignfilement(line);
		end;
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

		var_to_varfile := True;
		reset(Source);
		while not EOF(Source) do
		begin
			readln(Source, line);
			{      IF pos(outmarker, line)>0 THEN create_output(dest, line)}
			if (pos(outmarker_d, line) > 0) or (pos(outmarker_e, line) > 0) or (pos(outmarker_f, line) > 0) then
			{&VU16}
			begin
				if (pos(outmarker_e, line) > 0) then create_output(dest, line, 1)
				else
				begin
					if (pos(outmarker_d, line) > 0) then create_output(dest, line, 2)
					else create_output(dest, line, 3)
				end
			end

			else if (COPY(line, 8,4) = 'var ') and var_to_varfile then writeln(vardest, expand_vardefinition(line))
			else if (COPY(line, 8,4) = 'dim ') and var_to_varfile then writeln(vardest, expand_arraydefinition(line))
			else if (pos('procedure kern;', line) > 0) or (pos('procedure core;', line) > 0) or (pos('procedure kern_initialisierung;', line) > 0) then {&VU f¸r englische Version - V.Phan}
				var_to_varfile := True
			else expand_headerdefinition(line);
		end;

		check_double;
		create_definition;
		writeln(vardest, '{P   0}var begin_of_locals:boolean;');{&CK27b:neue Zeile}
		closefile(vardest);
		closefile(Source);
		GlobalUnlock(VHandle);{&CK13}
		GlobalFree(VHandle);{&CK13}
	end;{&CK13}
end;

{&CK10:Ende des eingefÅgten Blocks}

procedure temp_verzeichnis_leeren(alles_loeschen: Boolean);{&SB28: neu}
const
  pifchars: array[1..3] of String[208] =
    ('–b                              –Ä––                                                              ––  ' +
    '                                                             –––––––––––––––––––––––––––––––––––––––––––',
		'–––––––––––––––––––––––ˇP––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––' +
		'–––––––––––––––––––––––––––––––––––––––––––––––––––––––––MICROSOFT PIFEX–á––qWINDOWS 286 3.0–£ù––––',
    '–––WINDOWS 386 3.0–ˇˇπh–êJd–2–––––––– –––––––––––––––––––––––                                     ' + '                         ');
var
  dest: Text;
	i, j, pz, pz2: Integer;
  dateien: tsearchrec;
  dateiname, Source, destin, temp, shortpd, shorttd: array[0..255] of Char;
  datei: file;
  dateistring, altname: String;
  Exists: Boolean;
  function fileexists(dateiname: shortstring): Boolean;
	var
    datei: file;
  begin
    assignfile(datei, dateiname);
    {$i-}
		reset(datei);
    {$i+}
		if ioresult = 0 then
    begin
      fileexists := True;
      closefile(datei);
    end
    else fileexists := False;
  end;
begin
  if fileexists(mesfile) and not alles_loeschen then datei_kopieren(mesfile, td + '\mestmp.alt');
	Exists := False;
	SaveOldDeviceData(alles_loeschen);
	strpcopy(dateiname, td + '\*.*');
  altname := '';
  FindFirst(dateiname, faarchive, dateien);
  while (ioresult = 0) and (altname <> dateien.Name) do
    begin
      altname := dateien.Name;
    dateistring := uppercase(dateien.Name);
		if (dateien.Name <> '.') and (dateien.Name <> '..') then if alles_loeschen or not ((not alles_loeschen and ((dateistring = 'MESTMP.ALT') or (dateistring = 'SMESTMP.ALT'))) or (not alles_loeschen and (dateistring = 'VISEDIT.TXT')) or
				(not alles_loeschen and (dateistring = 'VAR.TMP')) or (not alles_loeschen and (dateistring = 'KERN.EXE')) or (not alles_loeschen and (getextfromfile(dateistring) = '.VED'))) then
      begin
        //			assignfile(datei,td+'\'+dateien.name);

				datei_loeschen(td + '\' + dateien.Name);{&SB117: ge‰ndert}
      end;
		FindNext(dateien);
  end;
  findclose(dateien);
  if not alles_loeschen then
  begin
		datei_kopieren(pd + '\pakmess.dll', td + '\pakmess.dll');
		datei_kopieren(pd + '\pakmath.dll', td + '\pakmath.dll');
    if compiler_vorhanden then
    begin
      datei_kopieren(pd + '\tpcw.exe', td + '\tpcw.exe');
      assignfile(dest, startbat);
      rewrite(dest);
			strpcopy(temp, pd + '\');
			getshortpathname(temp, shortpd, 255);
      strpcopy(temp, td + '\');
      getshortpathname(temp, shorttd, 255);
      writeln(dest, strpas(shorttd) + '\tpcw.exe ' + ' /T' + strpas(shortpd) + ' ' + strpas(shorttd) + '\kern.pas' + ' /U' + strpas(shortpd) + ' /q >' + strpas(shorttd) + '\t.err');{&CK49c: /T geÑndert}
      closefile(dest);
      assignfile(dest, td + '\tpcsuch.pif');
      rewrite(dest);
      for i := 1 to 3 do for j := 1 to 208 do if pifchars[i, j] in [#$d0, #$ef] then dec(pifchars[i, j], $D0);
      Write(dest, pifchars[1], pifchars[2], pifchars[3]);
      closefile(dest);
			assignfile(dest, td + '\tpcw.cfg');
			rewrite(dest);
			writeln(dest, '/T' + strpas(shortpd));
			writeln(dest, '/U' + strpas(shortpd));
			writeln(dest, '/I' + strpas(shorttd));
			writeln(dest, '/R' + strpas(shortpd));
      closefile(dest);
      assignfile(dest, td + '\tpcstart.pif');
			rewrite(dest);
			for i := 1 to 3 do for j := 1 to 208 do if pifchars[i, j] in [#$d0, #$ef] then dec(pifchars[i, j], $D0);
			Write(dest, pifchars[1], pifchars[2], pifchars[3]);
			closefile(dest);
		end;
	end;
end;

procedure temp_verzeichnis_loeschen;
var
	dateien: tsearchrec;
	dateiname: array[0..255] of char;
	dateistring, altname: String;
begin
	strpcopy(dateiname, td + '\*.*');
	altname := '';
	FindFirst(dateiname, faarchive, dateien);
	while (ioresult = 0) and (altname <> dateien.Name) do
	begin
		altname := dateien.Name;
		dateistring := uppercase(dateien.Name);
		if (dateien.Name <> '.') and (dateien.Name <> '..') then
			begin
				datei_loeschen(td + '\' + dateien.Name);{&SB117: ge‰ndert}
			end;
		FindNext(dateien);
	end;
	findclose(dateien);
end;

function WindowsVersion: Integer;{&SB36: neu}
var
	AllVersions: dword;
begin
	AllVersions := GetVersion;
	if (Hi(AllVersions) > 94) or (Lo(AllVersions) > 3) then WindowsVersion := 32
	else WindowsVersion := 16;
end;

procedure datei_loeschen(dateiname: string);{&SB117: neu}
var 
  datei: file;
begin
  Assign(datei, dateiname);
  {$i-}
  reset(datei);
  {$i+}
  if ioresult = 0 then
  begin
    Close(datei);
    rewrite(datei);
    Close(datei);
    erase(datei);
  end;
end;

function getinistring(inidatei, inistring, standardstring: String): String;{&SB121: neu}
var
  liste: TStringList;
  gefunden: Boolean;
  pz: Longint;
begin
  gefunden := False;
  if fileexists(pd + '\' + inidatei) then
	begin
    liste := TStringList.Create;
    liste.loadfromfile(pd + '\' + inidatei);
    pz := 0;
    repeat
      if wertx('=', liste[pz], 1) = inistring then
      begin
        gefunden := True;
        getinistring := wertx('=', liste[pz], 2);
      end;
      inc(pz);
    until gefunden or (pz = liste.Count);
    liste.Free;
  end;
  if not gefunden then getinistring := standardstring;
end;

procedure writeinistring(inidatei, inistring, setstring: String);
var 
  liste: TStringList;
  gefunden: Boolean;
  pz: Longint;
begin
	liste := TStringList.Create;
  if fileexists(pd + '\' + inidatei) then liste.loadfromfile(pd + '\' + inidatei)
  else
  begin
    liste.add('[PAKMA]');
  end;
  gefunden := False;
	pz := 0;
  repeat
    if wertx('=', liste[pz], 1) = inistring then if not gefunden then
      begin
        gefunden := True;
        liste[pz] := inistring + '=' + setstring;
      end
      else
      begin
        liste.Delete(pz);
        dec(pz);
      end;
    inc(pz);
  until pz = liste.Count;
  if not gefunden then liste.add(inistring + '=' + setstring);
  liste.SaveToFile(pd + '\' + inidatei);
  liste.Free;
end;

function checkstartwerte: Boolean;
var 
  Source: textfile;
  line: String;
	t, code: Integer;
  ergebnis: Real48;
begin
  checkstartwerte := True;
  if fileexists(var_datfile) then
  begin
    assignfile(Source, var_datfile);
		reset(Source);
    while not EOF(Source) do
    begin
      repeat
        if not EOF(Source) then readln(Source, line);
      until (trim(line) <> '') or EOF(Source);
      for t := 1 to entry_vars do if line[t] in ['%', '$', '?'] then line[t] := ' ';
      val(trim(COPY(line, 4 * entry_vars + 1, entry_vars)), ergebnis, code);
      if (code <> 0) and (trim(COPY(line, 4 * entry_vars + 1, entry_vars)) <> '') then checkstartwerte := False;
    end;
    closefile(Source);
  end;
end;

function MergeCoreLists: TStringList;
var Liste, TempListe: TStringList;
begin
	Liste := TStringList.Create;
	TempListe := TStringList.Create;
	if FileExists(kernprogramm_erweiterung_editorfile_Init) then TempListe.LoadFromFile(kernprogramm_erweiterung_editorfile_Init);
	Liste.AddStrings(TempListe);
	if FileExists(kernprogramm_erweiterung_editorfile_Ausgabe) then TempListe.LoadFromFile(kernprogramm_erweiterung_editorfile_Ausgabe)
	else TempListe.Clear;
	Liste.AddStrings(TempListe);
	TempListe.LoadFromFile(kernprogramm_editorfile);
	Liste.AddStrings(TempListe);
	TempListe.Free;
	MergeCoreLists := Liste;
end;

end.