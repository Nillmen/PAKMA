{&og203: Soundausgabe von Wav-files integriert - Import aus MMSYSTEM.DLL}
{&CK54: Initialisierung fÅr erste Mausmessung korrigiert
{&CK53: vorb()-Ablage fÅr MauszÑhlen fÅr zweikanaliges Messen korrigiert
{&CK52: Mauszeiger per Vorgabe unsichtbar, wenn Mausmessung verwendet wird}

{&CK51: Me·typen fÅr Ausgaben werden nicht verwendet, Feldformat soll aber
        nicht geÑndert werden.

{&CK49: KlÑrungsbedarf: Karte mu· auch bei Reproduktion initialisiert werden.

{&CK44: StReset ausgeklammert, weil ZÑhlen nicht mehr funktionierte. KlÑrungs-
        bedarf!!! - mit Box 2000 wieder eingefÅgt, nur fÅr alte Box deaktiviert}

{&CK48/CK50: bei Durchsicht bzgl. Repro-Zeitverhalten geÑndert}

{&CK47: Zeitverzîgerung ohne Karte jetzt unabhÑngig von Zahl der KanÑle

{&OG104: Umstellung PAKMA.INI im PAKMA-Verzeichnis}
{&SB117: Dateien lˆschen nun auch unter NT mˆglich}
{&SB121: PAKMA-DIR auch unter NT auffindbar}
{ ver‰ndert von Marcus Heidkamp 03.05.99 }

{&CK43: Umstellung der Warteschleifen fÅr Hardware

{&SB30: "Kern is terminated." wurde ab und zu auf den Bildschirm geschrieben}

{&CK42: CPUSPEED (schon vor Jahren geplant) mi·t die benîtigte Zeit des
        Rechners fÅr eine Warteschleife, damit die fÅr Computer ohne Karte
        nachgebildeten Wartezeiten rechnerunabhÑngig etwa gleich laufen}

{2/98: Prozedur sonarclick: testet nur das Ansto·en des Sonarmeters.
       Funktioniert unabhÑngig von Me·mode.}

{12/97: ZÑhlmessung jetzt auch mit der Maus mîglich}
{11/97:  fÅr neue Karte: Bit-Ausgabe grÅndlich getestet; Bit-Eingabe auf
         neue Port-C-Programmierung umgestellt und optimiert.
{10/97:  enthÑlt fÅr Spannungsmessung Doppelausgabe und Warteschleifen.
{CONST   XWAIT = 200;           siehe Kommentar {Extrawarten}

{&CK40: Reproduktionen (auch ohne Karte) stÅrzen nicht mehr ab, wenn keine
      Me·daten vorhanden waren

{1/97 - &CK31: Voreinstellung ist jetzt h_aufl (hires); Umschaltung auf alten
      Modus geschieht mit n_aufl (lores).

{1/97 - &CK30: Kennung fÅr Bit-Ausgabe jetzt 01010000. Intermittierende
      Bit-Ausgabe repariert, Bit-Ausgabe/U-Generator entflochten.

{1/97 - &CK29: Korrekturen an Bit-Eingabe: Steuerung von PC2 ergÑnzt,
      Steuerung Ein-/Ausgabeport fÅr Kombination mit Bit-Ausgabe ergÑnzt.

{29.2.96  -  jetzt als DLL}

{29.2.96  -  VERST mu· 16 Indexelemente(pro Kanal) haben statt 4}

{25.11.95 - MAXFELD kann jetzt auf 16 erhîht werden; kompatibel zu alten
          Me·dateien; Abfangen einer unzulÑssigen Kanalnummer}

{12.11.95 - &CK20: Korrektur von &CK17: _ZAEHLEN darf NICHT aufgerufen
          werden, bevor Me·zeit abgelaufen ist. (Nur fÅr EinzelzÑhlmessung)

{12.11.95 - &CK19: schaltet ZÑhlerinterrupts ab, nachdem eine Einzel-
          ZÑhlmessung ausgefÅhrt wurde. }

{&CK14: war ein Irrtum}

{2.11.95 - &CK17: Bei EinzelzÑhlmessung mu· nicht nur SELECT (_ZAEHLEN)
         aufgerufen werden, sondern auch der ZÑhler gestartet (@QUASI)
         und die Wartebedingung auf den nÑchsten Interrupt (RP=WP) erfÅllt
         werden.}

{2.11.95 - &CK16: Bei Einzelmessungen wird als Schreibpointer RP statt WP
         verwendet. Dies hat den Vorteil, da· die Werte dahin geschrieben
         werden, wo mes_w sie auch erwartet; so wird verhindert, da· RP und
         WP asynchron laufen. (Es darf nicht umgekehrt RP an WP angepa·t
         werden, da WP bei Programmlauf als Modell bzw. ohne Karte nicht
         benutzt wird.) WP dient bei Einzelmessung nur noch, um auf WP<>RP
         (d.h. ZÑhlung durch Interrupt beendet) zu warten.}

{2.11.95 - &CK15: Wenn eine Schrittfolge (fÅr einen Me·typ) definiert
         wird, werden alle anderen Me·typen automatisch auf Einzelmessung
         (EVENT) eingestellt. (Interne Verarbeitung reagierte in solchen
         FÑllen sowieso entsprechend.) Erleichtert Handling der ASM-Routinen.

{1.11.95 - &CK13: beseitigt einen lange vorhandenen schweren Fehler bei der
         Interruptbearbeitung; es wurde nÑmlich nach Umschaltung des Me·typs
         ein Interrupt nach dem neuen Me·typ MTYP bewertet, obwohl die
         Schrittfolgesteuerung nur fÅr den Me·typ IniMTyp gÅltig ist.
         Der Pointer SELECT fÅr die Auswahl der aktuellen Me·routine wird
         daher gesplittet in SELECT und ISELECT, wobei der Interrupt
         per ISELECT immer eine IniMTyp-Messung durchfÅhrt; der aktuelle
         aktuelle MTYP ist SELECT zugeordnet und wird nur bei Einzelmessung
         aufgerufen.


{16.10.95 - &CK12a-d: ein paar Aufrufe von IOResult eingefÅgt, damit - auch
	bei vorher aufgetretenen IO-Fehlern - in jedem Fall die Me·wertdatei
	geschlossen wird und spÑtere Dateioperationen in jedem Fall ausgefÅhrt
	werden.

{16.10.95 - &CK11: Verbesserung einer Korrektur vom letzten Mal. Die dynamische
	Variable mu· so gro· angelegt werden, da beim spÑteren Speichern
	eine Variable der Grî·e MAX[Typ] erwartet wird.

{16.10.95 - &CK10: Defaultpfad fÅr temporÑres Verzeichnis - wenn das in
	PAKMA.INI angegebene Verzeichnis nicht existiert, stimmte mit der
	Deklaration in PAKGLOB und RUN_NEU nicht Åberein!}

{21.9.95 - &CK9a-f: Eine Beeinflussung der Reproduktionsgeschwindigkeit ist
         jetzt auch bei Projekten mîglich, die KEINEN Me·aufruf enthalten,
         (Verzeichnis Modelle), und zwar wird jeder AUSGABE-Befehl um ca.
         0,1 sec (bewertet mit Reproduktionsfaktor) verlangsamt.

{21.9.95 - &CK8a-d: Fehlerkorrektur: Feldgrî·e fÅr Me·werte kann nicht mehr
         durch das Einlesen einer alten Me·wertdatei geÑndert werden. Dadurch
         ist die Reproduktion von Projekten mit fortlaufender Messung, die
         noch mit 512 Me·werten (statt aktuell 1024) pro Feld aufgenommen 
         wurden, wieder mîglich.

{21.9.95 - &CK7a-g: keine Fehlerkorrektur, aber eine Verbesserung: die 
         Warteschleife im MES-Befehl wird in jedem Fall abgebrochen, wenn
         das Me·datenfeld voll belegt ist. (Dadurch stÅrzten Projekte
         mit fortlaufender Messung beim ZWEITEN Me·befehl nicht mehr ab.)

{21.9.95 - &CK6: Die Prozedur fÅr die GeschwindigkeitsÑnderung korrigiert,
         damit bei Me·typen<>ZAEHLEN die richtigen Timerdaten Åbermittelt
         werden.

{21.9.95 - &CK4: Die hiermit bezeichneten Korrekturen der letzten énderung
        kînnen wieder entfernt werden.

{15.9.95-CK5a-d: Korrektur CK3 erneut korrigiert - Einzelschrittmodus war nicht
          mehr sicher. Wenn mehr MES_W-Befehle als AUSGABE-Befehle kommen, 
          darf im Interrupt fÅr jeden MES_W-Befehl die Indexposition um 1
          erhîht werden.

{7.9.95 - &CK3a-m: (die lÑngst geplanten) Prozeduren MESS_WEITER und MESS_WARTEN
    implementiert. MESS_WARTEN verhindert bei angehaltenem Kernprogramm bei
    Interrupts von der Me·karte das HochzÑhlen des Feldindizes; MESS_WEITER
    erlaubt dies nach Fortsetzen des Kernprogramms wieder. MESS_EINMAL zÑhlt
    nur eine Indexposition weiter, was fÅr einen Einzelschritt benîtigt wird.
    Der momentane Zustand wird in der neuen Variablen KERN_ANGEHALTEN
    gespeichert.

{2.8.95 - &CK2: recalc_Waits so erweitert, da· nicht nur die CPU-Warteschleife,
    sondern auch der Timer auf der Me·karte angepa·t wird}

{ 8.6.95 - &CK1a-d: procedure recalc_Waits hinzugefÅgt, mittels der eine
    GeschwindigkeitsÑnderung von KERN.PAS aus mîglich ist. ZusÑtzlich
    mu· dafÅr der vom Kernprogramm im s_folg-Befehl Åbergebene Parameter
    dt global in Prg_dt gespeichert werden.

{ 30.4., m_bereich fuer h_aufl }
{ 17.6., temp-dateiname wird aus ini gelesen }
{ 21.6., bug ausgebessert: altes <--> neues dateiformat (mit com_x) }
{ 2.8., bug ausgebessert: stuerzt nicht mehr ab bei field overflow }
{ 3.8., bug ausgebessert: stuerzt nicht mehr ab bei schnellem repro }
{ 4.8., _RS232 prozedur }
{ 9.8., _U_METER fuer h_aufl korrigiert }
{ 11.8., transmit & receive unabhaengig vom bios wegen dsr }
{ 16.8., mes_warte + windows comm }
{ 26.8., int abschalten nach overflow }
{ 27.8., maxmes auf 1024 }
{ 9.9., gleichzeitig zaehlen+u_meter }
{ 25.11., alles auf real + sp_w }
{ 2.12., englische namen fuer procs, RELAISBIT ok }

{%PK Pakma.ini auf Pakma.ini umbenannt}


{$DEFINE windows}           { insert '$' for win compile }
{$define IONEU}

library PAKMESS;
{$C FIXED PRELOAD PERMANENT}
{$IFDEF windows} {$B-,F-,I-,R-,S-,V-}
{$ELSE}          {$B-,E-,F-,I-,R-,S-,O-,V-}
{$ENDIF}

{$IFDEF IONEU}
  {$R dll_neu.res}
{$ELSE}
  {$R dll_alt.res}
{$ENDIF}


uses wintypes, wincrt, strings, toolhelp, win31,winprocs;

type
  inistr = string[20];
  wordarray = array[0..40] of word;   {ohne Funktion, nur zum Debuggen}

CONST   XWAIT = 200;          {Extrawarten}

const
{$IFNDEF windows}
  tmpfile = 'D:\MESTMP';
  errfile = 'D:\T.ERR';
{$ELSE}
  tmpname = 'MESTMP';
  errname = 'T.ERR';            {&CK-}
{%PK Pakma.ini auf Pakma.ini umbenannt}
  inifile = {$ifdef usa} 'PAKMA_E.INI' {$else}
   {$ifdef fra} 'PAKMA_F.INI' {$else} 'PAKMA.INI' {$endif}{$endif};
{$ENDIF}

const
  pNO = 0;
  pODD = 1;
  pEVEN = 3;

var
  REPROWERT: byte;

{$IFDEF windows}

var tmpfile: string[40];
    errfile: string[40];
{$ENDIF}

type
  sfolgtyp = (invalid, event, quasi, fortl, interm);
  mestyp   = (zaehl, u_met, maus, bitaus, bitein, com_x);  {&CK51}
   {Achtung: Lasttyp=bitein!
    Bitaus wird nicht mehr verwendet, aber fÅr DateikompabilitÑt benîtigt. }
const
  intno = $F;
  L = 0;
  H = 2;
  BASE = $100;

  p_A_O = 0;
{$IFDEF IONEU} {gilt nur, wenn Hardware-I/O-Umschaltung von Port A mîglich}
  p_A_I = 8;
{$ELSE}
  p_A_I = 0;
{$ENDIF}
  p_B = 1;
  p_C = 2;
  p_ctl = 3;
  p_MODE = $C0;

  ctl_alle = 3;                  {&CK*: Åberall statt ctl1 zu verwenden!}
  cnt1_0 = 4;
  cnt1_1 = 5;
  cnt1_2 = 6;
  ctl1 = 7;
  cnt2_0 = $C;
  cnt2_1 = $D;
  cnt2_2 = $E;
  ctl2 = $F;
  cnt3_0 = $8;                  {&CK*:ZÑhlerbaustein #3}
  cnt3_1 = $9;
  cnt3_2 = $A;
  ctl3 = $B;

  U_WAIT : word = 200;

  maxmes = 1024;
  maxfeld = 16;
{$IFDEF IONEU}
  maxcnt  = 6;                          {&CK-}
{$ELSE}
  maxcnt  = 4;
{$ENDIF}
  lasttyp = bitein {com_x};
  s_types = 'EQFI';

{$IFDEF windows}
  e_flen = 'f_laenge: Feldl‰nge kann hier nicht mehr ge‰ndert werden';
  e_hires = 'h_aufl: Nur g¸ltig mit u_meter';
  e_alloc = 'vorb: WARNUNG: Feld bereits alloziert';
  e_vorrk = 'vor_rueck/sonar/echo: Nur g¸ltig mit z‰hlen';     {&CK*}
  e_trig = 'trig: Ung¸ltige Triggerung';
  e_sfolg = 's_folg: Ung¸ltiger Parameter';
  e_verst = 'm_bereich: Ung¸ltige Verst‰rkung';
  e_ovfl = 'mes_w/mes_wp: WARNUNG: Feld¸berlauf';
  e_maxfeld = 'mes_p/mes_wp: Kanal existiert nicht';
  e_baud = 'seriell: Ung¸ltige Baudrate';
  e_serial = 'seriell: Ung¸ltige Einstellung';
  w_data_overflow = 'Es konnten nicht alle Meﬂwerte gespeichert werden. Erhˆhen Sie ggf. f_laenge.';
  e_maus_no_s_folg = 'F¸r MAUSZAEHLEN kann keine Schrittfolge verwendet werden';
{$ELSE}
  e_flen = 'f_laenge: FeldlÑnge kann hier nicht mehr geÑndert werden';
  e_hires = 'h_aufl: Nur gÅltig mit u_meter';
  e_alloc = 'vorb: WARNUNG: Feld bereits alloziert';
  e_vorrk = 'vor_rueck/sonar/echo: Nur gÅltig mit zaehlen';     {&CK*}
  e_trig = 'trig: UngÅltige Triggerung';
  e_sfolg = 's_folg: UngÅltiger Parameter';
  e_verst = 'm_bereich: UngÅltige VerstÑrkung';
  e_ovfl = 'mes_w/mes_wp: WARNUNG: FeldÅberlauf';
  e_maxfeld = 'mes_wp: Kanal existiert nicht';
  e_baud = 'seriell: UngÅltige Baudrate';
  e_serial = 'seriell: UngÅltige Einstellung';
  w_data_overflow = 'Es konnten nicht alle Me·werte gespeichert werden. Erhîhen Sie ggf. f_laenge.';
  e_maus_no_s_folg = 'FÅr MAUSZAEHLEN kann keine Schrittfolge verwendet werden';
{$ENDIF}

  ASIZE: array[mestyp] of word = (2, 4, 2, 2, 4, 0);
{$IFDEF IONEU}
  PORTS: array[0..maxcnt-1] of byte = (cnt2_2, cnt1_2, cnt1_1, cnt1_0, cnt3_1, cnt3_2);  {&CK-}
{$ELSE}
  PORTS: array[0..maxcnt-1] of byte = (cnt2_2, cnt1_2, cnt1_1, cnt1_0);  {&CK-}
{$ENDIF}
  vff: array[0..3] of real = (0.125/128, 1.0/128, 2.0/128, 8.0/128);
  vffhi: array[0..3] of real = (1.0, 0.1, 0.01, 0.001);

var
  fdebug :byte;                          {&?&CK-}
  EV_TIM: array[mestyp] of sfolgtyp;
  VERST: array[1..16] of byte;          {&CK-: vorher nur 4 (!) KanÑle}
  POLAR: byte;

  RELAISBIT: byte;
  SETQUARZ: byte;
  SPLITIRQ: word;
  SCHAN_SPLIT, ECHAN_SPLIT: word;
  LAST_ID: byte;                        {&CK*}

  LBOUND, UBOUND: byte;
  HIRES: word;
  MSTART: byte;
  DIFF: word;
  MTYP, iniMTYP: mestyp;
  INTT: word;
  VF: byte;
  SELECT,ISELECT: word;                 {&CK13: neuer Zeiger}
  DTIM: array[mestyp,0..1] of word;
  BIAS: array[0..5] of word;
  OVFLAG: word;
  ovmsgflag: boolean;
  SCHAN, ECHAN: word;
  SCHAN_, ECHAN_: word;                 {neu; _SCHAN aber nicht mehr da!}
  SFeld: word;
  SpFeld:  ARRAY[mestyp] of word;        {neu: ErgÑnzung von SFELD}
  Kan_Zahl: ARRAY[mestyp] of word;        {neu: ErgÑnzung von SFELD}
  MEAN, MEANC: word;
  TRIGV: word;
  TRIG1ST: byte;
  TRIGSTART: byte;
  ALLOC: array[mestyp,1..maxfeld] of pointer;
  RP, WP, MAX, LESMAX: array[mestyp] of word;  {&CK8a:1 neues Feld}
  ini, iniX: array[mestyp] of boolean;
  st: byte;                           {&CK-:jetzt 3 ZustÑnde}
  OLDINT: pointer;
  ONECH: word;
  RINC, WINC: array[mestyp] of word;
  DILAT: real;
  Prg_Dt: real;    {&CK1b: neue Variable}
  TIMCNT: byte;
  TIMVEC: pointer;
  CLOCKS,WAITS,DDT: longint;
  comini: array[1..4] of inistr;
{$IFDEF windows}
  comhandle: array[1..4] of integer;
{$ENDIF}
  COMINPUT: string;
  COMDOT, COMNUM: word;
  INIPOS: word;
  COMWAIT: word;
  COMADDR: word;
  UTEMP: byte;
  USERWAIT: word;
  SKIP_INT: byte;
  ausg_verzoegern: byte;  {&CK9b: neue Variable}
  Mwhelp_repwait: byte;       {&CK47: neue Variable}
  Sonaranz, Echoanz: byte;                                           {&CK*}
  Schan_Z, Echan_Z,
  IfaceCh, SubCh, IncCh, DelLatch, SonarCh: STRING[6]; {&CK*}
  SChan_umw, EChan_umw : word;
  Test_ECH             : word;
  Mausjetzt,Mausvorher :TPoint;                                       {&CK*}
  Mausfenster: TRect;
  Mausmodus: (Kein, Ort, Delta);
  Maus_unsichtbar: Integer;
  fl_maxmes:word;
  Reprowert_mem:byte;
{&Hei}
{ ver‰ndert von Marcus Heidkamp 03.05.99 }
  ST_WAIT: integer; { Schrittmotor Wartezeit (a.u.) }
{&Hei}

procedure run_error(txt:string);forward;
procedure warnung  (txt:string);forward;

procedure datei_loeschen(dateiname:string); {&SB121: neu}
var datei:file;
begin
  assign(datei,dateiname);
  rewrite(datei);
  close(datei);
  erase(datei);
end;

function getdirfromfile(ndatei:string):string; {&SB91: neu}
var pz:byte;
begin
  pz:=length(ndatei);
  repeat
    dec(pz);
  until (pz=0) or (ndatei[pz]='\');
  getdirfromfile:=copy(ndatei,1,pz-1);
end;

{&og203}

function Letzter_Pfad: String;
var datei:text;
    line:string;
    i:integer;

begin
  line:=getdirfromfile(paramstr(0)); {&og100}
  if line[length(line)]<>'\' then line:=line+'\';
  assign(datei,line+{$ifdef usa} 'PAKMA_E.INI' {$else}{$ifdef fra} 'PAKMA_F.INI' {$else}
   	'PAKMA.INI' {$endif}{$endif});
  reset(datei);
  repeat
      readln(datei,line);
  until eof(datei) or (pos('Datei5=',line)<>0);
  close (datei);

    if pos('Datei5=',line)<>0 then
    begin
         i:=pos ('=',line);
         line:=copy(line,i+1,length(line)-i);
         while (copy (line,length (line),1)<>'\') and (copy (line,length (line),1)<>':')
         do delete (line,length(line),1);
         Letzter_Pfad:=line;
    end else Letzter_Pfad:='';
end;

procedure wave (name:string; modus:byte);export;
Var
   filename: Array [0..255] of char;
   Flags: Word;
   line: String;

begin
(*   case modus of
        0:Flags:=SND_LOOP or SND_NODEFAULT;
        1:Flags:=SND_ASYNC or SND_NOSTOP or SND_NODEFAULT;
        2:Flags:=SND_ASYNC and SND_NOSTOP or SND_NODEFAULT;
        3:Flags:=SND_ASYNC or SND_NODEFAULT;
        4:Flags:=SND_SYNC or SND_NOSTOP or SND_NODEFAULT;
        5:Flags:=SND_SYNC and SND_NOSTOP or SND_NODEFAULT;
        6:Flags:=SND_SYNC or SND_NODEFAULT;
   end;
   line:=Letzter_Pfad;
   if line[length(line)]<>'\' then line:=line+'\';
   StrPCopy(filename,line+name);
   SndPlaySoundFile (filename,flags);*)
end;

{/&og203}

function getinivalue(inidatei,inistring,standardstring:string):string; {&SB121: neu &OG104}
var datei:text;
    line:string;
    windir:array[0..255] of char;
begin
  getinivalue:=standardstring;
  line:=getdirfromfile(paramstr(0)); {&og100}
  if line[length(line)]<>'\' then line:=line+'\';
  assign(datei,line+inidatei);
  reset(datei);
  begin
    repeat
      readln(datei,line);
    until eof(datei) or (copy(line,1,pos('=',line)-1)=inistring);
    if copy(line,1,pos('=',line)-1)=inistring then getinivalue:=copy(line,pos('=',line)+1,length(line)-pos('=',line))
    else getinivalue:=standardstring;
    close(datei);
  end
end;


procedure wait30us; near; assembler;            {&CK43:neue Prozedur}
asm
  PUSH   CX
  MOV    CX,U_WAIT
@WAIT:
  OR     CX,CX
  OR     CX,CX
  LOOP   @WAIT
  POP    CX
  RET
end;

procedure XINT; near; assembler;
asm
  CLI
  IN      AL,21H
  OR      AL,80H
  OUT     21H,AL
  STI
  MOV     AX,3500H+intno
  INT     21H
  MOV     DX,WORD PTR [OLDINT.L]
  MOV     AX,WORD PTR [OLDINT.H]
  MOV     WORD PTR [OLDINT.L],BX
  MOV     WORD PTR [OLDINT.H],ES
  PUSH    DS
  MOV     DS,AX
  MOV     AX,2500H+intno
  INT     21H
  POP     DS
end;

procedure INT_H; assembler;
asm
  CLI                   {&CKINT}
  PUSHA
  PUSH    DS
  PUSH    ES
  MOV     AX,SEG @DATA
  MOV     DS,AX
  CMP     BYTE PTR [SKIP_INT],1         {&CK-}
  JE      @IGNORE
  INC     WORD PTR [INTT]
{            MOV AX,[ECHAN]{&CKINT}
{            AND AX,$FFFC
             JZ @DONOTSTOP
             NOP
             @DONOTSTOP:}
  CALL    wait30us
  CALL    WORD PTR [ISELECT]    {&CK13: Zeiger geÑndert}
@IGNORE:                                {CK-}
{ STI                                        {&CKINT: vorher zu Beginn}
  MOV     AL,20H
  OUT     20H,AL
  POP     ES
  POP     DS
  POPA
  IRET
end;

procedure WAIT; near; assembler;
  asm
    PUSH DX
    MOV  DX,U_WAIT
    SHR  DX,1                             {&CK43}
@W: DEC  DX
    JNZ  @W                               {Extrawarten}
    POP  DX
    RET
  end;

(*
procedure OUT_DX_AL_2_WAIT; near; assembler;
  asm
    PUSH DX
    MOV  DX,XWAIT
@W: DEC  DX
    JNZ  @W                               {Extrawarten}
    POP  DX
    OUT  DX,AL
    NOP
    OUT  DX,AL
    RET
  end;
*)
procedure OUT_DX_AL_2; near; assembler;
  asm
    OUT  DX,AL
    NOP
    OUT  DX,AL
    RET
  end;

procedure OUT_DX_AL_2S; near; assembler;
  asm
{   OUT  DX,AL
    NOP}
    OUT  DX,AL
    NOP
    OUT  DX,AL
    RET
  end;

procedure OUT_DX_AL_1S; near; assembler;
  asm
{   OUT  DX,AL
    NOP}
    OUT  DX,AL
    RET
  end;

procedure OUT_DX_AL_1; near; assembler;
  asm
    OUT  DX,AL
    RET
  end;


procedure LATCH; near; assembler;
asm
  {INT 3}
             MOV DX,BP
             AND DX,$FFFC
             JZ @DONOTSTOP
             NOP
             @DONOTSTOP:

  MOV     AL,BYTE PTR DS:[BP.IFACECH]   {&& énderung kehrt Richtung um!!}
  XOR     AH,AH
  MOV     DI,AX{}
  MOV     AH,BYTE PTR [DI.PORTS]
  MOV     AL,00001000B
  MOV     DX,BASE.ctl_alle
  OR      DL,AH
  MOV     CL,AH
  SHR     AX,2
  CALL   OUT_DX_AL_1S
  MOV     DL,CL
  IN      AL,DX
  MOV     AH,AL
  IN      AL,DX
  XCHG    AL,AH
  MOV     CX,AX
  SHL     DI,1
  XCHG    AX,WORD PTR [DI.BIAS]
  SUB     AX,CX
{ IF      AX>$FF00 THEN AX:=0 {ZÑhler hat vorwÑrts gezÑhlt}
@DONE:
end;

procedure IDOUT; near; assembler;
asm
  MOV     DX,BASE.p_A_O
  MOV     AL,01000100B
  CALL   OUT_DX_AL_2S
  MOV     DL,p_C
  MOV     AL,010B
  CALL   OUT_DX_AL_2S
  MOV     CX,U_WAIT
  SHR     CX,3                          {&CK43}
@WAIT:
  LOOP    @WAIT
  MOV     DL,p_A_O
  MOV     AL,AH
  XOR     AL,[RELAISBIT]
  MOV     [LAST_ID],AL
  CALL   OUT_DX_AL_2S
  MOV     DL,p_C
  MOV     AL,110B
  CALL   OUT_DX_AL_2S
end;

procedure SONARIDOUT; near; assembler;
asm
  XOR     AH,BYTE PTR DS:[BP.SONARCH]
  AND     AH,$FD
  JMP     IDOUT
end;

procedure PC2_IDOUT; near; assembler;
asm
  MOV     DX,BASE.p_C
  MOV     AL,110B
  CALL   OUT_DX_AL_2S
  JMP     IDOUT
end;

procedure PC2_SONARIDOUT; near; assembler;
asm
  MOV     DX,BASE.p_C
  MOV     AL,110B
  CALL   OUT_DX_AL_2S
  XOR     AH,BYTE PTR DS:[BP.SONARCH]
  AND     AH,$FD
  JMP     IDOUT
end;

var v_a, v_b, v_c, v_d, v_e, v_f, v_g: integer;
procedure CLICK_OUT_DX_AL; near; assembler;
  asm
      MOV  CX,[v_b]
@out: OUT  DX,AL        {jede Portausgabe}
      LOOP @out         {wird v_e mal wiederholt}
      RET
  end;

procedure CLICK_IDOUT; near; assembler;
asm
        MOV     CX,[v_c]
@WAIT1: LOOP    @WAIT1
        MOV     DX,BASE.p_A_O
        MOV     AL,01000100B               {Kennung fÅr ZÑhlen-Steuerung}
        CALL    CLICK_OUT_DX_AL            {an Port A ausgeben}
        MOV     CX,[v_d]
@WAIT2: LOOP    @WAIT2
        MOV     DL,p_C
        MOV     AL,010B                    {Bit PC2 von High auf Low}
        CALL    CLICK_OUT_DX_AL
        MOV     CX,[v_e]         {original:33}
@WAIT3: LOOP    @WAIT3
        MOV     DL,p_A_O
        MOV     AL,AH                      {Steuerwort fÅr Sonar/ZÑhlen}
        CALL    CLICK_OUT_DX_AL            {an Port A ausgeben}
        MOV     DL,p_C
        MOV     AL,110B                    {Bit PC2 von Low auf High, damit}
        MOV     CX,[v_f]                   {Steuerwort Åbernommen wird}
@WAIT4: LOOP    @WAIT4
        CALL    CLICK_OUT_DX_AL
end;
procedure sonarclick(a,b,c,d,e,f,g:integer); export;
begin
v_a:=a; v_b:=b; v_c:=c; v_d:=d; v_e:=e; v_f:=f; v_g:=g;
asm
{SonarEchoVorr 012345  SCHAN   ECHAN  IFACE4 IFACE6  SUB_CH INC_CH DELL SONA(AND 1)
8    1  2  0   SSII.II  133456 223456  0123  012435  000000 444444 110000 800000}
        CLI
        MOV     DX,BASE.p_ctl
        MOV     AL,p_MODE
{       CALL    CLICK_OUT_DX_AL}
        MOV     AH,BYTE PTR [a]   {SONARCH}
        CALL    CLICK_IDOUT{}                   {Sonar auf Normalzustand}
        MOV     CX,[v_g]          {orig: -}
@WAIT1: LOOP    @WAIT1
        MOV     AH,BYTE PTR [a]
        XOR     AH,00010000B      {SONARCH+16}
        CALL    CLICK_IDOUT                     {Sonar ansto·en}
        MOV     CX,[v_g]          {orig: 266}
@WAIT2: LOOP    @WAIT2
        MOV     AH,BYTE PTR [a]   {SONARCH}     {Sonar-ZÑhltor îffnen}
        CALL    CLICK_IDOUT
        STI
end;end;


procedure CHKBUF; near; assembler;
asm
  CLD            {&CK-: lîscht Direction-Flag fÅr aufeinanderfolg.STOSB/STOSW}
  MOV     BP,[SCHAN]
  MOV     SI,WORD PTR [BX.WP]
  MOV     AX,WORD PTR [BX.ASIZE]
  MOV     CX,[ECHAN]
  SUB     CX,BP
  MOV     DX,2
  SHL     DX,CL
  DEC     DX
  MOV     CX,BP
  SHL     DX,CL
  MOV     CX,word ptr [BX.WINC]
  AND     CX,DX
  CMP     CX,DX
  JNE     @INC
  NOT     DX
  AND     word ptr [BX.winc],DX                     {&CK-}
  SUB     SI,AX
  MOV     CX,word(-1)                               {&CK-}
  JMP     @NOINC
@INC:
  NOT     DX                            {&CK-}
  MOV     word ptr [BX.winc],DX                     {&CK-}

{  MOV     CL,BYTE PTR [KERN_ANGEHALTEN]  {&CK3d: neue Zeile}
{  AND     BYTE PTR [KERN_ANGEHALTEN],1   {&CK3e: neue Zeile}
{  INC     CL                             {&CK3f: neue Zeile}
{  AND     CL,2                           {&CK3g: neue Zeile}
{  JNZ     @NOINC                         {&CK3h: neue Zeile}
  ADD     AX,SI
  DEC     AX
{ CMP     AX,WORD PTR [BX.MAX]}          {&CK*:Original. Andere Grenze.}
  CMP     AX,32767                       {Grenze fÅr zuverlÑssige Vergleiche}
  SBB     CX,CX
  JB      @INCOK

  MOV     [OVFLAG],CX                 { 0 = overflow, otherwise ok }
  PUSHF   {&CKINT}
  CLI
  MOV     AL,20H
  OUT     20H,AL
  IN      AL,21H
  OR      AL,80H
  OUT     21H,AL
  POPF {&CKINT} {statt STI}
  JMP     @DONE
@INCOK:
  INC     AX
  MOV     WORD PTR [BX.WP],AX
@NOINC:

  CMP     SI,WORD PTR [BX.MAX]          {&CK*:anders bei öberlauf}
  JB      @NO_OVFL                      {&CK*:anders bei öberlauf}
  MOV     SI,WORD PTR [BX.MAX]          {&CK*:anders bei öberlauf}
  SUB     SI,WORD PTR [BX.ASIZE]        {&CK*:anders bei öberlauf}
@NO_OVFL:

  MOV     DX,Word PTR [BX.SPFELD]     {&CK-}
  SHL     BX,3                        {&CK-}
  ADD     BX,DX                       {&CK-}
  ADD     BX,BP
  SHL     BX,2
  ADD     BX,OFFSET ALLOC
@DONE:
  CMP     BYTE PTR [REPROWERT],0
  JE      @DDONE
  POP     DX            {bewirkt Doppel-RET}
@DDONE:
end;

procedure XLATCH; near; assembler;
asm
  {INT 3}
             MOV DX,BP
             AND DX,$FFFC
             JZ @DONOTSTOP
             NOP
             @DONOTSTOP:
  MOV     DI,1
  OR      DI,DI
  JZ      @PORT0
  MOV     DI,BP
@PORT0:
  MOV     AH,BYTE PTR [DI.PORTS]
  MOV     AL,00001000B
  MOV     DX,BASE.ctl_alle
  OR      DL,AH
  MOV     CL,AH
  SHR     AX,2
  CALL   OUT_DX_AL_1S
  MOV     DL,CL
  IN      AL,DX
  MOV     AH,AL
  IN      AL,DX
  XCHG    AL,AH
  MOV     CX,AX
  SHL     DI,1
  XCHG    AX,WORD PTR [DI.BIAS]
  SUB     AX,CX
@DONE:
end;



procedure SONARSIG; near; assembler;   {Original-Prozedur aus SONARSIG5}
asm   {Aufruf: - am Ende von _ZAEHLEN, wenn I/F/Q}

  MOV     BX,[SCHAN]
  MOV     AL,BYTE PTR [BX.SCHAN_Z+1]
  XOR     AH,AH
  MOV     BP,AX
  MOV     BX,[ECHAN]
  MOV     AL,BYTE PTR [BX.ECHAN_Z+1]
  MOV     TEST_ECH,AX
@NEXTCHN:
  CMP     BP,[TEST_ECH]
  JA      @DONE
  CMP     BYTE PTR DS:[BP.SONARCH],0
  JZ      @SKIP
  CMP     [SETQUARZ],0
  JZ      @NORMAL
  DEC     [SETQUARZ]
  MOV     AH,00100000B                  {&CK:not anz}
  CALL    PC2_SONARIDOUT
  JMP     @SKIP
@NORMAL:
  MOV     DX,BASE.p_ctl
  MOV     AL,p_MODE
  CALL   OUT_DX_AL_2S
  MOV     AH,00000000B                  {&CK:anz}
  CALL    PC2_SONARIDOUT
  MOV     AH,00010000B                  {&CK:anz}
  CALL    SONARIDOUT
  MOV     CX,U_WAIT                     {&CK43}
{ SHR     CX,0}
@WAIT:
  LOOP    @WAIT
  MOV     AH,00000000B                  {&CK:anz}
  CALL    SONARIDOUT
@SKIP:
  INC     BP
  JMP     @NEXTCHN
@DONE:
end;


procedure SONARLATCH; near; assembler;  {identisch mit SONARSIG bis auf CALL LATCH}
asm  {Aufruf: - in _ZAEHLEN wÑhrend Trig-Warten bei Einzel
              - MULT CHAN in Setiface, wenn ZAEHL & Originalmodus (fÅr E)}
  MOV     BX,[SCHAN]
  MOV     AL,BYTE PTR [BX.SCHAN_Z+1]
  XOR     AH,AH
  MOV     BP,AX
  MOV     BX,[ECHAN]
  MOV     AL,BYTE PTR [BX.ECHAN_Z+1]
  MOV     TEST_ECH,AX
@NEXTCHN:
  CMP     BP,[TEST_ECH]
  JA      @DONE
  CMP     BYTE PTR DS:[BP.SONARCH],0
  JZ      @SKIP
  CMP     [SETQUARZ],0
  JZ      @NORMAL
  DEC     [SETQUARZ]
  MOV     AH,00100000B                  {&CK:not anz}
  CALL    PC2_SONARIDOUT
  JMP     @SKIP
@NORMAL:
  MOV     DX,BASE.p_ctl
  MOV     AL,p_MODE
  CALL   OUT_DX_AL_2S
  MOV     AH,00000000B                  {&CK:anz}
  CALL    PC2_SONARIDOUT
  MOV     AH,00010000B                  {&CK:anz}
  CALL    SONARIDOUT
  MOV     CX,U_WAIT                     {&CK43}
{ SHR     CX,0}
@WAIT:
  LOOP    @WAIT
  MOV     AH,00000000B                  {&CK:anz}
  CALL    SONARIDOUT
@SKIP:
  CALL    LATCH
  INC     BP
  JMP     @NEXTCHN
@DONE:
end;



procedure CHKTRIG; near; assembler;
asm
  PUSHF   {&CKINT}
  CLI
  MOV     AX,[TRIGV]
  OR      AX,AX
  JZ      @NOTRIG
  CMP     BP,[SCHAN]
  JNZ     @NOTRIG
  SUB     DI,DX
  TEST    AH,40H
  JZ      @ABSTRIG
  CMP     BYTE PTR [TRIG1ST],1
  JNZ     @DONE
  SUB     CX,ES:[DI]
@ABSTRIG:
  SHR     DX,1
  ADD     DI,DX
  CWD
  AND     AH,3FH
  SUB     CX,AX
  XOR     CX,DX
  SUB     CX,DX
  JGE     @THRESH
  MOV     BYTE PTR [TRIGSTART],1
@TRIGWAIT:
  STC
  POPF   {&CKINT}{statt STI}
  RET
@THRESH:
  CMP     BYTE PTR [TRIGSTART],1
  JNZ     @TRIGWAIT
  MOV     WORD PTR [TRIGV],0
  ADD     DI,4
@NOTRIG:
  CLC
  POPF   {&CKINT}{statt STI}
  RET
@DONE:
  ADC     BYTE PTR [TRIG1ST],0
  ADD     DI,DX
  POPF   {&CKINT}{statt STI}
end;

procedure _ZAEHLEN; near; assembler;
asm
    MOV    DX,BASE.p_ctl        {&CK*}
    MOV    AL,p_MODE            {&CK*}
    CALL   OUT_DX_AL_1S               {&CK*}

    CMP    [ECHOANZ],0            {&CK-}
    JNZ    @STARTZAEHLEN          {&CK-}
    INC    [ECHOANZ]
    MOV    AH,00110000B
{   CALL   PC2_IDOUT{}                                  {&CK:not anz}{17.2.:weg}
@STARTZAEHLEN:

  MOV     BX,zaehl*2
  CALL    CHKBUF
  JCXZ    @Z_END                {Overflow}  {ab hier anderes _ZAEHLEN:Z561}

  MOV     CX,BX
  MOV     BX,[SCHAN]
  MOV     AL,BYTE PTR [BX.SCHAN_Z+1]
  XOR     AH,AH
  MOV     BP,AX
  MOV     BX,[ECHAN]
  MOV     AL,BYTE PTR [BX.ECHAN_Z+1]
  MOV     TEST_ECH,AX
  MOV     BX,CX
@NEXTCHN:
  CMP     BP,[TEST_ECH]
  JA      @Z_END
{ MOV     AX,[SPLITIRQ]
  TEST    AX,127
  JZ      @CHN_OK
  SUB     AX,BP
  JS      @ENDCHN
@CHN_OK:         }
  LES     DI,[BX]
  ADD     DI,SI
@TRYAGAIN:
  PUSH    DI
  CALL    LATCH
  POP     DI
  CMP     BYTE PTR DS:[BP.SUBCH],0
  JZ      @VORRUECK
  SUB     AX,ES:[DI]
  NEG     AX        {&CK-: ErgÑnzung; hierdurch bleibt VorwÑrts VorwÑrts.}
@VORRUECK:
  STOSW
  ADD     BL,BYTE PTR DS:[BP.INCCH]
  MOV     CX,AX
  MOV     DX,4
  CALL    CHKTRIG       {benîtigt DX=LÑnge, CX=letzter Wert (vorher in AX)}
  JC      @NOTYET
@ENDCHN:
  INC     BP
  JMP     @NEXTCHN
@NOTYET:
  PUSH    BP        {&CK-: BP auf bisherigem Kanal lassen!}
  PUSH    BX        {&CK-: wird vielleicht fÅr @NEXTCHN noch gebraucht}
  MOV     BP,[SCHAN]     {&CK-: BP:=SCHAN/BX:=ECHAN wird im Aufruf erledigt. Ist flexibler.}
  MOV     BX,[ECHAN]
  CALL    SONARLATCH
  POP     BX
  POP     BP
  CMP     BYTE PTR [EV_TIM],event
  JE      @TRYAGAIN
  SUB     WORD PTR [WP],2
  JMP     @DONE
@Z_END:
  CMP     [SPLITIRQ],0
  JZ      @NOSPLIT
  MOV     AX,[SCHAN]
  XCHG    AX,[SCHAN_SPLIT]
  XCHG    AX,[SCHAN]
  MOV     AX,[ECHAN]
  XCHG    AX,[ECHAN_SPLIT]
  XCHG    AX,[ECHAN]
@NOSPLIT:
  CMP     BYTE PTR [EV_TIM],event
  JE      @DONE
  JMP     SONARSIG
@DONE:
end;


procedure _MES_MAUS; near; assembler;
asm
  MOV     AL, [Reprowert]
  MOV     [Reprowert_mem], AL
  CMP     AL, 7                 {Originalmessung ohne Karte}
  JNE     @MESSEN
  MOV     [Reprowert], 0
@MESSEN:
  MOV     BX,maus*2
  CALL    CHKBUF
  JCXZ    @DONE                 {Overflow}
  MOV     BP,0
  MOV     AX, [Mausjetzt.X]
  SUB     AX, [Mausvorher.X]
@NEXTCHN:
  LES     DI,[BX]
  ADD     DI,SI
  STOSW
  ADD     BL,4
  INC     BP
  MOV     AX,[Mausjetzt.Y]
  SUB     AX,[Mausvorher.Y]
  CMP     BP,1          {0=X, 1=Y-Koordinate}
  JBE     @NEXTCHN
@DONE:
  MOV     AL, [Reprowert_mem]
  MOV     [Reprowert], AL
end;


procedure _U_METER; near; assembler;
asm
  MOV     BX,u_met*2
  CALL    CHKBUF
  OR      CX,CX
  JNZ     @NEXTCHN
  RET
@NEXTCHN:
  LES     DI,[BX]
  ADD     DI,SI
@TRYAGAIN:
  MOV     AX,[MEAN]
  MOV     [MEANC],AX
  XOR     AX,AX
  STOSW
  STOSW
  SUB     DI,4
@TRIGWAIT:
{$IFNDEF IONEU}
  MOV     DX,BASE.p_B
  MOV     AL,00111111B
  CALL    OUT_DX_AL_2
{$ENDIF}
  MOV     AL,BYTE PTR DS:[BP.VERST]
  STOSB
  AND     AL,7FH
  OR      AX,BP
  OR      AL,[POLAR]
  MOV     [UTEMP],AL
  MOV     DX,BASE.p_A_O
  CALL    OUT_DX_AL_2
@AVERAGE:
{$IFNDEF IONEU}
  MOV     DX,BASE.p_B
  MOV     AL,00011111B
  CALL    OUT_DX_AL_2
{$ENDIF}
  MOV     DX,BASE.p_ctl
  MOV     AL,10B
  CALL    OUT_DX_AL_2
{$IFNDEF IONEU}
  MOV     DL,p_B
  MOV     AL,00111111B
  CALL    OUT_DX_AL_2
{$ENDIF}
  MOV     CX,USERWAIT       {&CK43}  {frÅher 200bis300 mehr als unten}
@WAITLATCH:
  PUSHA                     {&CK*:verlÑngert Schleife um Faktor 18}
  POPA
  LOOP    @WAITLATCH        {&CK!!! Warteschleife 1, VOR Ansto· der Messung}

  MOV     DL,p_ctl
  XOR     AL,AL
  CALL    OUT_DX_AL_2
  INC     AX
  CALL    OUT_DX_AL_2   {&CK**}

  MOV     CX,[USERWAIT]      {&CK43} {Original: USERWAIT=200. }
@WAIT:
  LOOP    @WAIT             {&CK!!! Warteschleife 2, NACH Ansto· der Messung}
{$IFNDEF IONEU}
  MOV     DL,p_B
  MOV     AL,00101111B
  CALL    OUT_DX_AL_2
{$ENDIF}
  CALL    @READPORT
  CMP     [HIRES],CX
  JNZ     @HIRES
  SUB     AL,[POLAR]
  SBB     CX,CX
  ADD     ES:[DI],AL
  XCHG    CX,AX
  ADC     ES:[DI+1],AX
  MOV     CH,AL

  MOV     DL,p_A_O
  MOV     AL,[UTEMP]
  CALL    OUT_DX_AL_2
  MOV     DL,p_ctl
  MOV     AL,11B
  CALL    OUT_DX_AL_2
  MOV     AL,ES:[DI-1]
  TEST    AL,80H
  JNZ     @AUTOBER
@STORED:
  ADD     DI,3
  MOV     DX,7
  CALL    CHKTRIG
  JC      @TRIGWAIT
  SUB     DI,3
  DEC     WORD PTR [MEANC]
  JNZ     @AVERAGE
  MOV     CX,[MEAN]
  CMP     CX,1
  JA      @DIV
@NODIV:
  ADD     BX,4
  INC     BP
  CMP     BP,[ECHAN]
  JBE     @NEXTCHN
  RET
@AUTOBER:
  MOV     AH,ES:[DI]
  CMP     AH,[LBOUND]
  JBE     @TOOLARGE
  CMP     AH,[UBOUND]
  JBE     @STORED
  CMP     AL,80H
  JBE     @STORED
  SUB     AL,20H
@TOOLARGE:
  ADD     AL,10H
  CMP     AL,0B0H
  JA      @STORED
  MOV     BYTE PTR DS:[BP.VERST],AL
  DEC     DI
  JMP     @TRYAGAIN
@DIV:
  MOV     AL,ES:[DI+2]
  CBW
  MOV     DX,ES:[DI]
  XCHG    AX,DX
  IDIV    CX
  STOSW
  CWD
  XCHG    AX,DX
  STOSB
  JMP     @NODIV
@HIRES:
  MOV     AH,AL
  CALL    @READPORT
  MOV     CH,[POLAR]
  SUB     AX,CX
  SBB     CL,CL
  SAR     AX,4
  OR      CH,CH
  JNZ     @BI_P
  AND     AH,0FH
@BI_P:
  ADD     ES:[DI],AX
  ADC     ES:[DI+2],CL
  MOV     CX,AX

  MOV     DL,p_A_O
  MOV     AL,[UTEMP]
  CALL    OUT_DX_AL_2
  MOV     DL,p_ctl
  MOV     AL,11B
  CALL    OUT_DX_AL_2
  JMP     @STORED
@READPORT:
  NOP
  NOP
  NOP
  NOP
  NOP
  NOP
  NOP
  NOP
  NOP
  MOV     DL,p_A_I
  IN      AL,DX
  XCHG    CX,AX
{$IFNDEF IONEU}
  INC     DX
  MOV     AL,00111111B
  CALL    OUT_DX_AL_2
{$ENDIF}
  MOV     DL,p_ctl
  XOR     AL,AL
  CALL    OUT_DX_AL_2
  INC     AX
  CALL    OUT_DX_AL_2
{$IFNDEF IONEU}
  MOV     DL,p_B
  MOV     AL,00101111B
  CALL    OUT_DX_AL_2
{$ENDIF}
  XCHG    CX,AX
  XOR     CL,CL
  RET
end;

procedure _BIT_EIN; near; assembler;
asm
  MOV     BX,bitein*2
  CALL    CHKBUF
  CMP     CX,0
  JZ      @E_OVFL                      {JCXZ, aber hierfÅr Sprung zu weit}
  LES     DI,[BX]
  ADD     DI,SI

{$IFDEF IONEU}
{ port[BASE + p_A_O] := id;
  port[BASE + p_C] := PC2Reset=2;
  port[BASE + p_A_O] := data;
  port[BASE + p_C] := PC2Set=6;}

  MOV     DX,BASE.p_C
  MOV     AL,4            {4}{0:kein 128-er Problem}
  OUT     DX,AL

  MOV     AX,081h
  MOV     DL,p_a_O
  OUT     DX,AL

  MOV     DL,p_C
  MOV     AL,0           {0}
  OUT     DX,AL

  MOV     CX,[U_WAIT]
@WAIT:
  MOV     BX,28
@WAITB:
  DEC     BX
  JNZ     @WAITB
  LOOP    @WAIT

  MOV     DL,p_A_I
  IN      AL,DX

@STORE:
  STOSW

  CALL    WAIT
  MOV     DL,p_C
  MOV     AL,4
  OUT     DX,AL
  CALL    WAIT

{$ELSE}
  MOV     DX,BASE.p_ctl
  MOV     AL,101B
  OUT     DX,AL                   {&CK29:wesentliche ErgÑngzung}
  MOV     DX,BASE.p_B
  MOV     AL,00111111B
  OUT     DX,AL
  MOV     AX,081H
  MOV     DX,BASE.p_a_O
  OUT     DX,AL
  INC     DX
  MOV     AL,00011111B
  CALL    OUT_DX_AL_2
  MOV     DL,p_ctl
  MOV     AL,100B
  OUT     DX,AL
  MOV     DL,p_ctl
  MOV     AL,10B
  OUT     DX,AL

  MOV     CX,[USERWAIT]
  MOV     CX,1
@WAIT:
  LOOP    @WAIT
  MOV     DL,p_B
  MOV     AX,00101111B
  OUT     DX,AL
  MOV     DL,p_A_I
  IN      AL,DX

  CMP     AL,1
  JNE     @STORE
                    {&CK29: falls 1 gelesen, Check mit modifizierter Kennung}
    MOV     DL,p_ctl
    MOV     AL,101B
    OUT     DX,AL
    MOV     DX,BASE.p_B
    MOV     AL,00111111B
  OUT     DX,AL
    MOV     AX,083H
    MOV     DX,BASE.p_a_O
    OUT     DX,AL
    INC     DX
    MOV     AL,00011111B
    OUT     DX,AL
    MOV     DL,p_ctl
    MOV     AL,100B
    OUT     DX,AL
    MOV     DL,p_ctl
    MOV     AL,10B
    OUT     DX,AL
    MOV     CX,[USERWAIT]
  @WAIT2:
    LOOP    @WAIT2
    MOV     DL,p_B
    MOV     AX,00101111B
    OUT     DX,AL
    MOV     DL,p_A_I
    IN      AL,DX
    CMP     AL,249
    JE      @STORE
    MOV     AL,1      {wie zuerst gelesen}

@STORE:
  STOSW
  MOV     DL,p_ctl          {&CK29:fehlte, wurde an p_A_I ausgegeben!}
  MOV     AL,11B
  OUT     DX,AL
  MOV     AL,101B
  OUT     DX,AL
  MOV     DL,p_B            {&CK29:fehlte, nîtig fÅr Kombination mit bit_aus}
  MOV     AL,00000000B
  OUT     DX,AL
{$ENDIF}

@E_OVFL:
end;

{$IFNDEF windows}
procedure POLL; near; assembler;
asm
  XOR     CX,CX
  MOV     DI,[COMWAIT]
@RESPOND:
  IN      AL,DX
  AND     AL,AH
  CMP     AL,AH
  JZ      @SIG_OK
  LOOP    @RESPOND
  DEC     DI
  JNZ     @RESPOND
  DEC     DI
@SIG_OK:
end;
{$ENDIF}

procedure _RS232; near; assembler;
asm
  MOV     BX,com_x*2
  CALL    CHKBUF
  OR      CX,CX
  JNZ     @MEMOK
  JMP     @R_OVFL
@MEMOK:
  LES     DI,[BX]
  ADD     DI,SI
  PUSH    ES
  PUSH    DI
  MOV     SI,[INIPOS]
  LODSB
  OR      AL,AL
  JZ      @NOINI
  XOR     AH,AH
{$IFDEF windows}
  PUSH    [COMADDR]
  PUSH    DS
  PUSH    SI
  PUSH    AX
  CALL    WriteComm
{$ELSE}
  XCHG    BX,AX
@SENDINI:
  MOV     DX,[COMADDR]
  MOV     AX,1003H         { CTS }
  CALL   OUT_DX_AL_1
  INC     DX
  INC     DX
  CALL    POLL
  JNZ     @NOTREADY
  DEC     DX
  SHL     AH,1
  CALL    POLL
  JNZ     @NOTREADY
  SUB     DX,5
  MOV     AL,[SI]
  CALL   OUT_DX_AL_1
@NOTREADY:
  INC     SI
  DEC     BX
  JNZ     @SENDINI
{$ENDIF}
@NOINI:
{$IFDEF windows}
  XOR     CX,CX
  MOV     SI,OFFSET COMINPUT
@RETRY:
  PUSH    CX
  PUSH    SI
  MOV     CX,U_WAIT                     {&CK43}
{ SHR     CX,0}
@WAIT:
  LOOP    @WAIT
  PUSH    [COMADDR]
  PUSH    DS
  PUSH    SI
  PUSH    TYPE COMINPUT
  CALL    ReadComm
  POP     SI
  POP     CX
  ADD     SI,AX
  CMP     SI,OFFSET COMINPUT+15
  JAE     @READOK
  LOOP    @RETRY
@READOK:
  XCHG    AX,CX
  MOV     SI,OFFSET COMINPUT
{$ELSE}
  MOV     SI,OFFSET COMINPUT
@RECEIVE:
  MOV     DX,[COMADDR]
  MOV     AX,101H
  CALL   OUT_DX_AL_1
  INC     DX
  CALL    POLL
  JNZ     @NOCHAR
  SUB     DX,5
  IN      AL,DX
  MOV     [SI],AL
  INC     SI
  CMP     AL,13
  JNZ     @RECEIVE
@NOCHAR:
  MOV     CX,OFFSET COMINPUT
  SUB     SI,CX
  XCHG    SI,CX
{$ENDIF}
  XOR     BX,BX
  XOR     AH,AH
  CWD
  MOV     [COMNUM],SI
  INC     CX
@PTPOS:
  MOV     [COMDOT],SI
  XOR     AH,80H
@SIGN:
  XOR     AH,80H
@IGNORE:
  DEC     CX
  JZ      @PARSED
@DECIMAL:
  LODSB
  CMP     AL,'-'
  JZ      @SIGN
  CMP     AL,'.'
  JZ      @PTPOS
  SUB     AL,'0'
  JB      @IGNORE
  CMP     AL,9
  JA      @IGNORE
  TEST    AH,40H
  JNZ     @IGNORE
  TEST    AH,3FH
  JNZ     @NUMPOS
  MOV     [COMNUM],SI
@NUMPOS:
  INC     AH
  SHL     DX,1
  RCL     BX,1
  MOV     DI,DX
  MOV     BP,BX
  SHL     DX,1
  RCL     BX,1
  SHL     DX,1
  RCL     BX,1
  ADD     DL,AL
  ADC     AH,0
  ADC     BX,0
  ADD     DX,DI
  ADC     BX,BP
  CMP     BX,19
  JB      @OVFL
  OR      AH,40H
@OVFL:
  LOOP    @DECIMAL
@PARSED:
  TEST    AH,80H
  JZ      @MINUS
  NOT     DX
  NOT     BX
  ADD     DX,1
  ADC     BX,0
@MINUS:
  MOV     BH,3FH
  AND     BH,AH
  MOV     AX,[COMDOT]
  SUB     AX,[COMNUM]
  JBE     @PTOK
  SUB     BH,AL
@PTOK:
  POP     DI
  POP     ES
  MOV     AL,BH
  STOSB
  MOV     AX,DX
  STOSW
  MOV     AL,BL
  STOSB
@R_OVFL:
end;


function allocate(m: mestyp): boolean;
var
  i: word;
  b: boolean;
begin
{ if (REPROWERT<>0) then SELECT:=ofs(NUL);}     {&CK-:anders gelîst}
  MTYP:=m;
  allocate:=iniX[m];
  if (iniX[m]) then exit;
  iniX[m]:=true;
  if (ini[m]) then exit;
  ini[m]:=true;
  st:=2;
  for i:=1 to maxfeld do begin
    if ALLOC[m,i]=NIL THEN getmem(ALLOC[m,i],MAX[m]);   {&CK*:kann schon belegt sein}
    fillchar(ALLOC[m,i]^,MAX[m],0);
  end;
end;



procedure MULTCHAN; near; assembler;
asm
  {INT 3}
  inc byte ptr [fdebug]                 {&?&CK-}
  cmp byte ptr [fdebug],5
  jne @nobrk
  mov byte ptr [fdebug],0
  @nobrk:
           MOV     BX, [SCHAN]
           MOV     [SCHAN_], BX
           MOV     BX, [ECHAN]
           MOV     [ECHAN_], BX
           MOV     BX,0
{          MOV     [SPLITIRQ],BX}
           MOV     BL,[MTYP]

{@SETCHAN:}CLI
           DEC     DX
           MOV     [SCHAN],AX
           MOV     [ECHAN],DX


{             IF (mtyp=zaehl) and (sonaranz=2) and (chan>echoanz)}
{          CMP     BX,0
           JNZ     @NSETECHO
           CMP     [SONARANZ],2
           JNE     @NSETECHO
           INC     [SPLITIRQ]
           MOV     [ECHAN_SPLIT],DX
           MOV     AL, [ECHOANZ]
           MOV     [SCHAN_SPLIT],AX
           DEC     AX
           MOV     [ECHAN],AX}

@NSETECHO:

  {Interface steuern je nach Me·art: }

  MOV     AL,BYTE PTR [BX.EV_TIM]
  DEC     AX
  JZ      @EVENT                        {&CK-}
  TEST    BYTE PTR [REPROWERT],1        {&CK-}
  JNZ     @CONTROLRP                    {&CK-}
  DEC     AX
  JZ      @QUASI
  DEC     AX
  JZ      @FORTL
  JNZ     @INTERM


@EVENT:
  SHL     BX,1                                  {&CK20}
  CMP     BYTE PTR [MTYP], BYTE (zaehl)         {&CK20}
  JNE     @SOFORT                               {&CK20}
  TEST    BYTE PTR [REPROWERT],1        {&CK-}
  JNZ     @NOIFACE
  MOV     AX,[SELECT]                   {&CK19:neue Zeile}
  XCHG    AX,[ISELECT]                  {&CK19:neue Zeile}
  MOV     [SELECT], AX                  {&CK19:neue Zeile}
  CALL    @SETIFACE                            {}
{@CHKSEMA:}
  XOR     CX,CX
@INTOCC:
  XCHG    CX,[INTT]
  JCXZ    @INTOCC
  PUSHF  {&CKINT}
  CLI                                      {&CK19:neue Zeile}
  IN      AL,21H                           {&CK19:neue Zeile}
  OR      AL,80H                           {&CK19:neue Zeile}
  OUT     21H,AL                           {&CK19:neue Zeile}
  POPF   {&CKINT}{statt STI}
  MOV     AX,[SELECT]                   {&CK19:neue Zeile}
  XCHG    AX,[ISELECT]                  {&CK19:neue Zeile}
  MOV     [SELECT], AX                  {&CK19:neue Zeile}
  JMP     @CONTROLRP
@NOIFACE:
  TEST    BYTE PTR [REPROWERT],2
  JZ      @SOFORT
  MOV     CX,WORD PTR [WAITS]            {fÅr Reprowert=3/7}
  MOV     BX,WORD PTR [WAITS.H]          {wird vermutlich nicht mehr benutzt}{&CK50}
@CPUWAIT:
  SUB     CX,1
  SBB     BX,0
  MOV     DX,CX
  OR      DX,BX
  JNZ     @CPUWAIT
@SOFORT:                                        {&CK20}
  PUSH    BP                                    {&CK20}
  CALL    WORD PTR [SELECT]                     {&CK20}
  POP     BP                                    {&CK20}
  JMP     @CONTROLRP                           {}

@SETIFACE:
  CLI
  CMP     BYTE PTR [MTYP],zaehl
  JNE     @NOINI
{@INIPORT3:                             {&CK4:Neue Zeile}
{4 KanÑle fÅrs ZÑhlen initialisieren: &} {&& nur vielleicht unnîtig!!
  MOV     DI,3
@INIPORT:
  MOV     AH,BYTE PTR [DI.PORTS]
  MOV     AL,11001000B
  MOV     DX,BASE.3
  OR      DL,AH
  MOV     CL,AH
  SHR     AX,2
  OUT     DX,AL
  MOV     DL,CL
  MOV     AL,0FFH
  OUT     DX,AL
  OUT     DX,AL
  DEC     DI
  JNS     @INIPORT
{Timer setzen:}
@NOINI:
  MOV     DX,BASE.ctl2
  MOV     AL,01110100B
  OUT     DX,AL
  MOV     AL,00110100B
  OUT     DX,AL
  MOV     DL,cnt2_1
  SHL     BX,2
  MOV     AX,WORD PTR [BX.DTIM.H]
  TEST    [SPLITIRQ],127
  JE      @SETTIMHI
  SHR     AX,1
@SETTIMHI:
  OUT     DX,AL
  MOV     AL,AH
  OUT     DX,AL
  MOV     DL,cnt2_0
  MOV     AX,WORD PTR [BX.DTIM.L]
  OUT     DX,AL
  MOV     AL,AH
  OUT     DX,AL
  MOV     AL,20H
  OUT     20H,AL
           MOV     BYTE PTR [SKIP_INT],1               {}
           IN      AL,21H                        {&CK-:verschoben}
           AND     AL,7FH                        {&CK-}
           OUT     21H,AL                        {&CK-}
           STI
           MOV     BYTE PTR [SKIP_INT],1               {}
           CLI                                         {}
           MOV     BYTE PTR [SKIP_INT],0               {}
  MOV     WORD PTR [INTT],0

  SHR     BX,2
  CMP     BX,zaehl
  JNE     @ENDIFACE                     {&CK-}
  PUSH    BP
  CMP     BYTE PTR [REPROWERT],0
  JNZ     @NOSONAR                      {&CK-}
  CALL    SONARLATCH{}  {**mit: in voriger Version Ursache fÅr Sonar-ignorieren}
@NOSONAR:
  POP     BP
@ENDIFACE:
  STI
  RET

@INTERM:
  XOR     CX,CX
  XCHG    [MSTART],CL
  JCXZ    @CONTROLRP
@QUASI:
  CALL    @SETIFACE
  JMP     @CONTROLRP
@FORTL:
  XOR     CX,CX
  XCHG    [MSTART],CL
  JCXZ    @CONTROLRP
  CALL    @SETIFACE
  MOV     BL,[MTYP]                     {&CK7a: neue Zeile}
  XOR     BH,BH                         {&CK7b: neue Zeile}
  SHL     BX,1                          {&CK7c: neue Zeile}
  MOV     CX,[FL_maxmes]
  DEC     CX
  STI
@CHKINT:
  MOV     AX,WORD PTR [BX.MAX]          {&CK7d: neue Zeile}
  CMP     AX,WORD PTR [BX.WP]           {&CK7e: neue Zeile}
  JE      @EXITCINT                     {&CK7f: neue Zeile}
  XOR     AX,AX
  XCHG    AX,[INTT]
  SUB     CX,AX
  JA      @CHKINT
@EXITCINT:                              {&CK7g: neue Zeile}
  MOV     WORD PTR [BX.WP],32767        {&CK*: verhindert Warten von MWHELP}
  CLI
  IN      AL,21H
  OR      AL,80H
  OUT     21H,AL
{&CKINT: ohne  STI}

@CONTROLRP:
  MOV     BL,[MTYP]
  XOR     BH,BH
  CMP     BYTE PTR [BX.EV_TIM], event
  JNE     @INCRP

  SHL     BX,1
  MOV     AX, word ptr [BX.winc]         { AX:=WINC [Mtyp] }
  NOT     AX
  MOV     word ptr [BX.rinc], AX         { RINC [Mtyp]:= NOT WINC [MTyp]}
  MOV     AX, WORD PTR [BX.WP]
  SUB     AX, WORD PTR [BX.ASIZE]
  MOV     WORD PTR [BX.RP], AX           { RP[MTyp]:=WP[MTyp]-ASize[MTyp]}

  MOV     BX, [SCHAN_]  {&CK-}
  MOV     [SCHAN], BX
  MOV     BX, [ECHAN_]  {&CK-}
  MOV     [ECHAN], BX                    { Restauriere Schan/Echan nach Event}
  CMP     [MTYP], zaehl                          {&CK-}
  JNE     @DONE                                  {&CK-}
  TEST    BYTE PTR [REPROWERT],1        {&CK-}
  JNZ     @DONE                         {&CK-}
  MOV     BL,[INIMTYP]                           {&CK-}
  XOR     BH,BH                                  {&CK-}
  TEST    BYTE PTR [BX.EV_TIM], BYTE (event)     {&CK-}
  JZ      @SETIFACE                              {&CK-}
  JMP     @DONE                                  {&CK-}

@INCRP:
  SHL     BX,1                       {BX:=Mtyp}
  MOV     CX,[ECHAN]
  SUB     CX,[SCHAN]
  MOV     AX,2
  SHL     AX,CL
  DEC     AX
  MOV     CX,[SCHAN]
  SHL     AX,CL                      {AX:=2^Echan+...+2^Schan}
  TEST    WORD PTR [BX.RINC],AX
  JZ      @NOINC
  MOV     Mwhelp_repwait,1           {&CK47: hier entscheidet sich, ob Verzîgern bei Repro/ohne Karte OK}
  MOV     CX,WORD PTR [BX.RP]        {CX=neuer RP-Zeigerstand}
{ CMP     CX,WORD PTR [BX.MAX]}      {&CK*:Originalversion. Neue Grenze!}
  CMP     CX,32767                   {Grenze fÅr zuverlÑssige Vergleiche}
  JAE     @NOINC
  MOV     CX,WORD PTR [BX.ASIZE]
  ADD     WORD PTR [BX.RP],CX        { RP[MTyp]:=RP[MTyp]+ASize[MTyp]}
  MOV     word ptr [BX.rinc],AX
@NOINC:
  OR      word ptr [BX.rinc],AX

@DONE:
  MOV     BX, [SCHAN_]  {&CK-}
  MOV     [SCHAN], BX
  MOV     BX, [ECHAN_]  {&CK-}
  MOV     [ECHAN], BX                    { Restauriere Schan/Echan IMMER}
  STI                           {&CK-}
end;


procedure MAUS_MES; export;
var OldMTYP:mestyp;
var tr:trect;
{fÅr Mausmessung zusammengestrichene Kurzform der Prozedur MULTCHAN;
 festeingestellte Arbeitsweise: wie Einzelmessung ohne Warten auf ZÑhler.
 Wartezeit wird Åber Kernprogramm mit Windows-Timern realisiert.}
begin
  IF NOT iniX[maus]
        then begin OldMTyp:=MTyp; allocate(maus); MTyp:=OldMTyp end;

  IF MausModus=Delta
    THEN BEGIN  Mausvorher.X:=Mausjetzt.X; Mausvorher.Y:=Mausjetzt.Y END
    ELSE BEGIN  Mausvorher.X:=0          ; Mausvorher.Y:=0           END;

  GetCursorPos (Mausjetzt);
  Mausjetzt.Y:=GetSystemMetrics(SM_CYSCREEN)+Maus_Unsichtbar-Mausjetzt.Y-1;
  asm
    CLI
    MOV     BX, 0
    XCHG    BX, [SCHAN]
    MOV     CX, 1
    XCHG    CX, [ECHAN]
    PUSH    BX
    PUSH    CX
    PUSH    BP                                    {&CK20}
    CALL    _MES_MAUS
    POP     BP                                    {&CK20}

    MOV     BX,maus*2
    MOV     AX, word ptr [BX.winc]         { AX:=WINC [Mtyp] }

    NOT     AX
    MOV     word ptr [BX.rinc], AX         { RINC [Mtyp]:= NOT WINC [MTyp]}
    MOV     AX, WORD PTR [BX.WP]
    SUB     AX, WORD PTR [BX.ASIZE]
    MOV     WORD PTR [BX.RP], AX           { RP[MTyp]:=WP[MTyp]-ASize[MTyp]}
    POP     CX
    POP     BX
    MOV     [SCHAN],BX
    MOV     [ECHAN],CX
    STI
  end;
end;


procedure mes_r(kanal: real); export;
var
  chan: word;
begin
  IF MTYP=maus THEN BEGIN maus_mes; exit end;
  chan:=round(kanal);
  IF mtyp=zaehl THEN IF EChan_Z[chan]=#0 THEN chan:=maxfeld+1;
                     {IF chan>4 THEN chan:=maxfeld+1}
  IF (chan>=1) and (chan<=maxfeld)      {&CK-}
    THEN                                {&CK-}
      BEGIN
        IF (EV_TIM [MTYP] in [quasi,interm]) AND (Mstart=0)
          THEN BEGIN
            if chan<schan_umw then schan_umw:=chan;
            if chan>echan_umw then echan_umw:=chan;
            schan:=schan_umw-1; echan:=echan_umw-1;
            END;
        asm
          MOV     AX,[chan]
          MOV     DX,AX
          DEC     AX
          CALL    MULTCHAN
        end;
      END
    ELSE run_error(e_maxfeld);            {&CK-}
end;


procedure mes_p(kanal: real); export;
var
  chan: word;
  m: mestyp;            {&CK-}
  sp_neu : word;        {&CK-}
begin
  IF MTYP=maus THEN BEGIN maus_mes; exit end;
  chan:=round(kanal);
  IF Kan_zahl[mtyp] < chan then                            {&CK-:Anfang}
    begin
      Kan_zahl[mtyp]:=chan;
      IF SFeld*chan < maxfeld-chan then SpFeld[mtyp]:=SFeld*chan
                                   else SpFeld[mtyp]:=Maxfeld-chan;
    end;                                                   {&CK-:Ende}
  IF mtyp=zaehl THEN IF EChan_Z[chan]=#0 THEN chan:=maxfeld+1;
  IF (chan>=1) and (chan<=maxfeld)      {&CK-}
    THEN                                {&CK-}
      begin
        IF (EV_TIM [MTYP] in [quasi,interm]) and (splitirq=0)
          THEN IF (mtyp=zaehl) and (sonaranz=2) and (chan>echoanz)
            then begin splitirq:=1; schan:=0; echan:=echoanz-1; schan_split:=echoanz; echan_split:=chan-1 end
            else begin schan:=0; echan:=chan-1; END;

              IF (mtyp=zaehl) and (sonaranz=2) and (chan>echoanz) and (EV_TIM [MTYP]=event)
                 then
                  asm
                  MOV     AX,1
                  MOV     [SPLITIRQ],AX
                  MOV     DL,[ECHOANZ]
                  XOR     DH,DH
                  XOR     AX,AX
                  CALL    MULTCHAN
                  MOV     DX,[chan]
                  MOV     AL,[ECHOANZ]
                  XOR     AH,AH
                  CALL    MULTCHAN
                  DEC     [SPLITIRQ]
                  end
                else
        asm
          MOV     DX,[chan]
          XOR     AX,AX
          CALL    MULTCHAN
        end
      end
    ELSE run_error(e_maxfeld);            {&CK-}
end;

procedure mes; export;
begin
  IF MTYP=maus THEN maus_mes
    ELSE
      asm
        XOR     AX,AX
        MOV     DX,1
        CALL    MULTCHAN
      end;
end;

procedure NUL; near; assembler;
asm
  MOV     BL,[MTYP]
  CMP     BL,maus
  JNE     @MAKINDEX
  MOV     BL,maus
@MAKINDEX:
  XOR     BH,BH
  SHL     BX,1
  CALL    CHKBUF
end;


procedure gloesch; export;
var
  f: file;
  m: mestyp;                    {&CK-:zusÑtzliche Variable}
  i: word;                      {&CK-:zusÑtzliche Variable}
begin
  if (reprowert>0) and (reprowert<=5) then exit;   {&CK-:lîschen nur bei Original}

{  assign(f,tmpfile);} {&SB121: ausgeklammert}

  datei_loeschen(tmpfile); {&SB117: ge‰ndert}
                                {&CK-:ab hier Prozedur erweitert}
  for m:=zaehl to lasttyp do
    begin
      if (ALLOC[m,1]<>nil) then
        for i:=1 to maxfeld do begin
          freemem(ALLOC[m,i],MAX[m]);
          ALLOC[m,i]:=nil;
          end;
      ini[m]:=false;
      iniX[m]:=false;
    end;
  st:=0;
end;



procedure f_laenge(n: real); export;
var
  m: mestyp;
begin
  if (reprowert>0) and (reprowert<=5) then exit;   {&CK-: bei Repro wird MAX aus Datei gelesen}
  if st=2 then begin
     run_error(e_flen);
     exit;
     end;
  if st=1 then gloesch;
  fl_maxmes:=round(n)*maxmes;      {&CK-:fl_maxmes global; wichtig fÅr fortl}
  for m:=zaehl to lasttyp do
    MAX[m]:=fl_maxmes*ASIZE[m];
end;

procedure uni_p; export;
begin
  POLAR:=0;
  LBOUND:=51;  { .2*255 }
  UBOUND:=$FF;
end;

procedure bi_p; export;
begin
  POLAR:=$80;
  LBOUND:=25;  { .2*128 }
  UBOUND:=$80;
end;
{
procedure T_INT; near; assembler;
asm
  PUSH   AX
  PUSH   DS
  MOV    AX,SEG @DATA
  MOV    DS,AX
  ADD    BYTE PTR [TIMCNT],1
  JNZ    @INTDONE
  MOV    WORD PTR [CLOCKS],CX
  MOV    WORD PTR [CLOCKS.H],BX
@INTDONE:
  CALL   FAR PTR [TIMVEC]
  POP    DS
  POP    AX
  IRET
end;}

procedure mess_warten; export; {&CK-}
  begin
    Skip_INT:=1;
    IF IniX[Maus] THEN ClipCursor(NIL);
  end;

procedure mess_weiter; export;{&CK-}
  begin
    IF EV_TIM[INIMTYP]=interm THEN MSTART:=1;
    IF IniX[Maus] THEN ClipCursor(@Mausfenster);               {&CK42}
  end;


procedure Setze_Kanaltab; forward;  {&CK*}

function cpuspeed:longint; forward;     {&CK42}

procedure remove_errfile; export;
var
  f: text;
begin
  assign(f,errfile);
  rewrite(f);
{  writeln(f,'Kern is terminated.');} {&SB30: ausgeklammert}
  close(f);
end;


Function Maus_mes_wp (Achse:real):Integer;export;
Var a:Integer;
begin
     if round (Achse)=1 then a:=Mausjetzt.x
     else a:=Mausjetzt.y;
     Maus_mes_wp:=a;
end;

procedure SetzeMaus (x,y:Integer);export;
begin
  SetCursorPos(X, GetSystemMetrics(SM_CYSCREEN)+Maus_Unsichtbar-Y-1); {&CK54}
end;

procedure MausSichtbar;export;
Var MausZeiger:HCursor;
begin
(*  IF Maus_Unsichtbar=16384 THEN
    BEGIN
      GetCursorPos (Mausjetzt);
      SetCursorPos (Mausjetzt.X,Mausjetzt.Y-Maus_Unsichtbar);
      Mausjetzt.Y:=GetSystemMetrics(SM_CYSCREEN)+Maus_Unsichtbar-Mausjetzt.Y-1; {&CK54}
      Maus_Unsichtbar:=0;
    END;*)
{ MausZeiger:=LoadCursor(0,IDC_ARROW);
  SetCursor (MausZeiger);}
end;


procedure MausUnsichtbar;export;
Var MausZeiger:HCursor;
begin
(*  IF (Maus_Unsichtbar=0 ) AND ((Reprowert=0) OR (Reprowert=7)) THEN
    BEGIN
      Maus_Unsichtbar:=16384;
      Clipcursor(@Mausfenster);
      GetCursorPos (Mausjetzt);
      SetCursorPos (Mausjetzt.X,Maus_Unsichtbar+Mausjetzt.Y);
      Mausjetzt.Y:=GetSystemMetrics(SM_CYSCREEN)-Mausjetzt.Y-1;{&CK54}
    END;*)
{ MausZeiger:=LoadCursor(0,nil);
  SetCursor (MausZeiger);       }
end;


procedure mauszaehlen; export;
begin
  SELECT:=ofs(_MES_MAUS);
  IF NOT iniX[maus] then begin {&CK54:Koordinatenumrechnung nur beim Initialisieren}
      allocate(maus);
          GetCursorPos (Mausjetzt);
          Mausjetzt.Y:=GetSystemMetrics(SM_CYSCREEN)+Maus_Unsichtbar-Mausjetzt.Y-1;
      IF (MausModus=Kein) AND ((Reprowert=0) OR (Reprowert=7)) THEN
        BEGIN
          SetCursorPos (Mausjetzt.X,GetSystemMetrics(SM_CYSCREEN)+Maus_Unsichtbar-Mausjetzt.Y-1);
          iniX[maus]:=true;             {&CK42}
          clipcursor(@Mausfenster);     {&CK42}
          Mausunsichtbar;               {&CK52}
         END;
    END;

  MTYP:=maus;
  Mausmodus:=Delta;
end;


procedure mausort; export;
begin
  SELECT:=ofs(_MES_MAUS);
  IF NOT iniX[maus] then begin {&CK54:Koordinatenumrechnung nur beim Initialisieren}
      allocate(maus);
      IF (MausModus=Kein) AND ((Reprowert=0) OR (Reprowert=7)) THEN
          SetCursorPos (0,GetSystemMetrics(SM_CYSCREEN)+Maus_Unsichtbar-Mausjetzt.Y-1);
      iniX[maus]:=true;             {&CK42}
      clipcursor(@Mausfenster);     {&CK42}
      Mausunsichtbar;               {&CK52}
      Mausjetzt.Y:=1111;
    END;
  MTYP:=maus;
  Mausmodus:=Ort;
end;



procedure zaehlen; export;
begin
  SELECT:=ofs(_ZAEHLEN);
  if (allocate(zaehl)) then exit;       {**Einklammern fÅhrt zum 16-er-Fehler}
  asm
(*  MOV    DX,BASE.p_ctl        {&CK*}
    MOV    AL,p_MODE            {&CK*}
    OUT    DX,AL                {&CK*}  *)
  MOV     AH,00100000B
{ CALL    PC2_IDOUT                             {&CK:not anz}{17.2.:weg}

{$IFDEF IONEU}
  MOV     DI,5
{$ELSE}
  MOV     DI,3
{$ENDIF}
@INIPORT:
  MOV     AH,BYTE PTR [DI.PORTS]
  MOV     AL,11001000B
  MOV     DX,BASE.ctl_alle
  OR      DL,AH
  MOV     CL,AH
  SHR     AX,2
  CALL   OUT_DX_AL_1
  MOV     DL,CL
  MOV     AL,0FFH
  OUT     DX,AL
  OUT     DX,AL
  DEC     DI
  JNS     @INIPORT
  end;
end;



procedure u_meter; export;
begin
  SELECT:=ofs(_U_METER);
  if (allocate(u_met)) then ;
  asm
  MOV     DX,BASE.p_A_O
  MOV     AL,[LAST_ID]
  OUT     DX,AL
    MOV     DX,BASE.p_ctl
    MOV     AL,11B
    OUT     DX,AL
    MOV     AL,1B
    OUT     DX,AL
    MOV     AL,101B
    OUT     DX,AL
  end;
end;

procedure mes_warte(w: real); export;   {&CK43}
begin
{  userwait:=round(w*7);}    {&CK*:Originalprozedur endete hier. }
   if w>-100
     then USERWAIT:=round(U_WAIT*(1+w/100));
end;

procedure rs232(com: word); export;
begin
  SELECT:=ofs(_RS232);
  if (allocate(com_x)) then exit;
{$IFDEF windows}
  COMADDR:=comhandle[com];
  INIPOS:=ofs(comini[com]);
{$ELSE}
  asm
    PUSH    40H
    POP     ES
    MOV     SI,[com]
    DEC     SI
    MOV     AX,TYPE inistr
    MUL     SI
    ADD     AX,OFFSET comini
    MOV     [INIPOS],AX
    MOV     AL,ES:[SI+7CH]
    XOR     AH,AH
    SHL     AX,2
    MOV     [COMWAIT],AX
    SHL     SI,1
    SEGES
    LODSW
    ADD     AX,4
    MOV     [COMADDR],AX
  end;
{$ENDIF}
end;

procedure bit_ein; export;
begin
  SELECT:=ofs(_BIT_EIN);
  if (allocate(bitein)) then exit;
  asm
    MOV     DX,BASE.p_ctl
    MOV     AL,11B
    CALL   OUT_DX_AL_1
    MOV     AL,101B
    CALL   OUT_DX_AL_1
  end;
end;

{ MODUS       MES_W  Me·schleife_Z     ----Steuerbits----
 SonarEchoVorr 012345  SCHAN   ECHAN  IFACE4 IFACE6  SUB_CH INC_CH DELL SONA(AND 1)
0    0  -  0   IIII.II  123456 123456  0123  024135  000000 444444 000000 000000
1    0  -  1   ZZ.Z     135    246000  0123  012345  010101 040404 000000 000000
6    1  1  0   SII.II   12345  123450  023   02435   00000  44444  10000  20000
7    1  1  1   SZ.Z     124    135000  023   02345   00101  40404  10000  20000
8    1  2  0   SSII.II  133456 223456  0123  012435  000000 444444 110000 800000
9    1  2  1   SSZ.Z    1335   224600  0123  012345  000101 440404 110000 800000
10   2  1  0   SS.II    1234   123400  003   0245    0000   4444   1100   2300
11   2  1  1   SS.Z     1234   123400  00    0245    0000   4444   1100   2300
12   2  2  0   SSSI.II  133456 223456  0101  012345  000000 444444 111000 809000
13   2  2  1   SSS.Z    1334   223500  0101  01245   00001  44404  11100  80900  }

procedure Setze_Kanaltab;   {&CK*}
var modus:byte;
    Echan_4, IFace_4:string[6];
  begin
    Modus := 4*Sonaranz + 2*Echoanz + Diff;
    Case Modus of
           0,2,4: begin  Schan_Z:=#1#2#3#4#5#6 ;   Echan_Z:=#1#2#3#4#5#6 ;   Echan_4:=#1#2#3#4;     IFace_4:=#0#1#2#3;
               IfaceCh:=#0#2#4#1#3#5 ;   SubCh:=#0#0#0#0#0#0 ;   IncCh:=#4#4#4#4#4#4 ;   SonarCh:=#0#0#0#0#0#0;
      end; 1,3,5: begin  Schan_Z:=#1#3#5#1#1#1 ;   Echan_Z:=#2#4#6#0#0#0 ;   Echan_4:=#2#4#0#0;     IFace_4:=#0#1#2#3;
               IfaceCh:=#0#1#2#3#4#5 ;   SubCh:=#0#1#0#1#0#1 ;   IncCh:=#0#4#0#4#0#4 ;   SonarCh:=#0#0#0#0#0#0;
      end; 6:     begin  Schan_Z:=#1#2#3#4#5#1 ;   Echan_Z:=#1#2#3#4#5#0 ;   Echan_4:=#1#2#3#0;     IFace_4:=#0#2#3  ;
               IfaceCh:=#0#2#4#3#5   ;   SubCh:=#0#0#0#0#0   ;   IncCh:=#4#4#4#4#4   ;   SonarCh:=#2#0#0#0#0  ;
      end; 7:     begin  Schan_Z:=#1#2#4#1#1#1 ;   Echan_Z:=#1#3#5#0#0#0 ;   Echan_4:=#1#3#0#0;     IFace_4:=#0#2#3  ;
               IfaceCh:=#0#2#4#3#5   ;   SubCh:=#0#0#1#0#1   ;   IncCh:=#4#0#4#0#4   ;   SonarCh:=#2#0#0#0#0  ;
      end; 8:     begin  Schan_Z:=#1#3#3#4#5#6 ;   Echan_Z:=#2#2#3#4#5#6 ;   Echan_4:=#2#2#3#4;     IFace_4:=#0#1#2#3;
               IfaceCh:=#0#1#2#4#3#5 ;   SubCh:=#0#0#0#0#0#0 ;   IncCh:=#4#4#4#4#4#4 ;   SonarCh:=#4#0#0#0#0#0;
      end; 9:     begin  Schan_Z:=#1#3#3#5#1#1 ;   Echan_Z:=#2#2#4#6#0#0 ;   Echan_4:=#2#2#4#0;     IFace_4:=#0#1#2#3;
               IfaceCh:=#0#1#2#3#4#5 ;   SubCh:=#0#0#0#1#0#1 ;   IncCh:=#4#4#0#4#0#4 ;   SonarCh:=#4#0#0#0#0#0;
      end; 10,11: begin  Schan_Z:=#1#2#3#4#1#1 ;   Echan_Z:=#1#2#3#4#0#0 ;   Echan_4:=#1#2#3#0;     IFace_4:=#0#0#3  ;
               IfaceCh:=#0#2#4#5     ;   SubCh:=#0#0#0#0     ;   IncCh:=#4#4#4#4     ;   SonarCh:=#2#3#0#0    ;
      end; 12:    begin  Schan_Z:=#1#3#3#4#5#6 ;   Echan_Z:=#2#2#3#4#5#6 ;   Echan_4:=#2#2#4#4;     IFace_4:=#0#1#0#1;
               IfaceCh:=#0#1#2#3#4#5 ;   SubCh:=#0#0#0#0#0#0 ;   IncCh:=#4#4#4#4#4#4 ;   SonarCh:=#4#0#1#0#0#0;
      end; 13:    begin  Schan_Z:=#1#3#3#4#1#1 ;   Echan_Z:=#2#2#3#5#0#0 ;   Echan_4:=#2#2#4#4;     IFace_4:=#0#1#0#1;
               IfaceCh:=#0#1#2#4#5   ;   SubCh:=#0#0#0#0#1   ;   IncCh:=#4#4#4#0#4   ;   SonarCh:=#4#0#1#0#0#0;
      end;
    END;
  IF Modus=11 THEN  Echan_Z:=#1#2#3#4#0#0;
{$IFNDEF IONEU} {dann nur 4 ZÑhler mîglich}
  Echan_Z:=Echan_4;
  IFaceCh:=IFace_4;
  IF Modus>=12 THEN SonarCh:=#8#0#9#0#0#0;
{$ENDIF}

END;




procedure sonar(i: real); export;    {&CK*}
begin
  if (MTYP<>zaehl) then run_error(e_vorrk)
    else begin
      IF (i>=0) AND (i<=2) THEN
        BEGIN
          if (sonaranz=0) AND (Reprowert=0)  and (Echoanz<>0) then setquarz:=1;
          sonaranz:=trunc(i);
        END;
      echoanz:=1;
      Setze_Kanaltab;
    end;
  if (sonaranz=0) AND (Reprowert=0) then asm
    MOV    DX,BASE.p_ctl
    MOV    AL,p_MODE
    CALL   OUT_DX_AL_2S
    MOV     AH,00110000B
    CALL    PC2_IDOUT
    CALL    SONARLATCH
    end;
end;

procedure echo(i: real); export;    {&CK*}
begin
  if (MTYP<>zaehl) then run_error(e_vorrk)
    else begin
      IF (i=1) OR (i=2) THEN echoanz:=trunc(i);
      Setze_Kanaltab;
    end;
end;

procedure relais(i: integer); export;
begin
  if (i<>0) then RELAISBIT:=$80
  else RELAISBIT:=0;
asm
    MOV    DX,BASE.p_ctl        {&CK*}
    MOV    AL,p_MODE            {&CK*}
    CALL   OUT_DX_AL_1S               {&CK*}

  MOV     AH,[LAST_ID]
  AND     AH,$7F
  CALL    PC2_IDOUT{}

  end;
end;

procedure m_feld; export;
begin
  f_laenge(4);
end;

procedure vorb(feld: real); export;
var m:mestyp;
begin
  IF feld<1 THEN feld:=1;
  SFELD:=pred(round(feld));
  for m:=zaehl to lasttyp do        {&CK-: alles neu ab hier}
    begin
      RINC[m]:=0; WINC[m]:=0;
      RP[m]:=0;   WP[m]:=0;
      SpFeld[m]:=SFELD*kan_zahl[m];
    end;
end;


procedure m_bereich(v,kanal: real); export;
const
  vs: array[0..7] of real = (0.125,0.5,2.0,8.0,10.0,1.0,0.1,0.01);
var
  b: byte;
  i, p: word;
  chan: word;
begin
  chan:=round(kanal);
  if (HIRES=0) then p:=0 else p:=4;
  for i:=0 to 3 do
    if (v=vs[i+p]) then begin
       b:=i shl 4;
       if (chan<>0) then VERST[chan]:=b
       else fillchar(VERST,sizeof(VERST),b);
       exit;
    end;
  run_error(e_verst);
end;


procedure auto_bereich(kanal: real); export;
begin
  VERST[round(kanal)]:=$B0;   { 8(30H)|adapt(80H) }
end;


procedure n_aufl; export;       {&CK31}
begin
  if (MTYP=u_met) then begin
     HIRES:=0;
     fillchar(VERST,sizeof(VERST),$30);
  end else run_error(e_hires);
end;

procedure h_aufl; export;
begin
  if (MTYP=u_met) then begin
     HIRES:=1;
     fillchar(VERST,sizeof(VERST),0);
  end else run_error(e_hires);
end;

procedure seriell(com, baud, par, data, stop: word; cini: inistr); export;
{$IFDEF windows}
const
  scom: array[1..5] of char = 'COMx'#0;
var
  comstruc: TDCB;
{$ELSE}
const
  baudrates: array[0..7] of word =
    (110, 150, 300, 600, 1200, 2400, 4800, 9600);
var
  i: integer;
  error: boolean;
{$ENDIF}
begin
  comini[com]:=cini;
{$IFDEF windows}
  with comstruc do begin
    Id:=com-1;
    BaudRate:=baud;
    ByteSize:=data;
    case par of
      pNO: Parity:=NoParity;
      pODD: Parity:=OddParity;
      pEVEN: Parity:=EvenParity;
    end;
    case stop of
      1: StopBits:=OneStopBit;
      2: StopBits:=TwoStopBits;
    end;
    RlsTimeout:=0;
    CtsTimeout:=4;
    DsrTimeout:=0;
    Flags:=dcb_binary;
  end;
  scom[4]:=chr(com+$30);
  comhandle[com]:=OpenComm(@scom,128,128);
  if (SetCommState(comstruc)<0) then run_error(e_serial);
{$ELSE}
  i:=0;
  while (baud<>baudrates[i]) do begin
    inc(i);
    if (i>7) then begin
       run_error(e_baud);
       exit;
    end;
  end;
  case par of
    pNO, pODD, pEVEN: i:=(i shl 2)+par;
    else error:=true;
  end;
  case stop of
    1, 2: i:=(i shl 1)+stop-1;
    else error:=true;
  end;
  case data of
    7, 8: i:=(i shl 2)+data-5;
    else error:=true;
  end;
  if (error) then run_error(e_serial)
  else asm
    MOV     AX,[i]
    MOV     DX,[com]
    DEC     DX
    INT     14H
  end;
{$ENDIF}
end;

{&CK1c: neue Prozedur}         {&CK2: erheblich erweitert}
procedure recalc_Waits (t_dil:real);    {&CK-} export;
var
  t1, t2: word;
  mes_typ: mestyp;                             {&CK15: neuer SchleifenzÑhler}
  begin
    DILAT:=t_dil;                       {&CK-}
    WAITS:=round(Prg_dt*DILAT*CLOCKS);
    ddt:=round(Prg_dt*1.0e6*DILAT);
    if (ddt<30000) then begin
       t2:=2;
       t1:=ddt shr 1;
    end else begin
       t2:=ddt div 30000;
       t1:=30000+(ddt mod 30000) div t2;
       if (t2=1) then begin
          t2:=2;
          t1:=t1 shr 1;
       end;
    end;
  FOR mes_typ:=zaehl to com_x do begin {&CK-: neue Zeile}
    DTIM[mes_TYP,0]:=t2;
    DTIM[mes_TYP,1]:=t1;
    end;
    asm
  CLI                           {&CK6:Assemblerteil der Prozedur korrigiert}
  MOV     BL,[INIMTYP]
  XOR     BH,BH
  SHL     BX,2
  MOV     DX,BASE.cnt2_1
  MOV     AX,WORD PTR [BX.DTIM.H]
  OUT     DX,AL
  MOV     AL,AH
  OUT     DX,AL
  MOV     DL,cnt2_0
  MOV     AX,WORD PTR [BX.DTIM.L]
  OUT     DX,AL
  MOV     AL,AH
  OUT     DX,AL
  MOV     WORD PTR [INTT],0
  STI
  end;
end;

function Akt_Maus_St: longint; export;          {Vielfache von 25 ms}
  begin
    IF MTyp<>maus
      THEN Akt_Maus_St:=-1
      ELSE IF IniMTyp=maus
        THEN Akt_Maus_St:=ddt div 25000
        ELSE Akt_Maus_St:=0;
  end;

procedure s_folg(s: string; dt: real); export;
var
  t1, t2: word;
  mes_typ: mestyp;                             {&CK15: neuer SchleifenzÑhler}
begin
  s[1]:=upcase(s[1]);
  IF (s='F') AND (REPROWERT>0) AND (REPROWERT<=5) THEN s:='I';       {&CK-}
  IF s<>'E' THEN BEGIN                                  {&CK-}
    iniMTYP:=MTYP;
    ISELECT:=SELECT;                    {&CK13: neue Zeile}
    FOR mes_typ:=zaehl to com_x do EV_TIM[mes_typ]:=event; {&CK15: neu}
    END;
  byte(EV_TIM[MTYP]):=pos(s,s_types);
  if (EV_TIM[MTYP]=invalid) then begin
     run_error(e_sfolg);
     exit;
  end;
  Prg_Dt:=dt;   {&CK1d: neue Zeile}
  WAITS:=round(Prg_dt*DILAT*CLOCKS);
  ddt:=round(dt*1.0e6*DILAT);
  if (ddt<30000) then begin
     t2:=2;
     t1:=ddt shr 1;
  end else begin
     t2:=ddt div 30000;
     t1:=30000+(ddt mod 30000) div t2;
     if (t2=1) then begin
        t2:=2;
        t1:=t1 shr 1;
     end;
  end;
  DTIM[MTYP,0]:=t2;
  DTIM[MTYP,1]:=t1;
  MSTART:=1;
end;


procedure vor_rueck; export;
begin
  if (MTYP=zaehl) then DIFF:=1
                  else IF (MTYP<>maus) THEN run_error(e_vorrk);
  Setze_Kanaltab;
end;

procedure trig(t: string); export;
var
  e, s: integer;
  d: word;
  r: real;
begin
  if (chr(ord(t[1]) and $DF)<>'I') then begin
     run_error(e_trig);
     exit;
  end;
  s:=2;
  d:=0;
  if (t[2]='<') then d:=$8000 else if (t[2]<>'>') then dec(s);
  e:=ord(t[0]);
  if (e>2) then val(copy(t,s+1,e-s),r,e);
  if (e<>0) then begin
     TRIGV:=$4003;
     TRIGSTART:=1;
  end else begin
     TRIGSTART:=0;
     case (MTYP) of
       zaehl:
         TRIGV:=round(r) or $4000;
       u_met:
         if (HIRES=0) then TRIGV:=round(r/vff[VERST[1] shr 4])
         else TRIGV:=round(r/5.0*1000/vffhi[VERST[1] shr 4]);
     end;
  end;
  TRIGV:=TRIGV or d;
  TRIG1ST:=0;
end;

function MWHELP(kanal: word): longint; near; assembler;
asm
  MOV     ausg_verzoegern,0             {&CK8}
  MOV     CX,[kanal]
  DEC     CX
  MOV     AL,[MTYP]
  CMP     AL,maus
  JNE     @CBW
  MOV     AL,maus
@CBW:
  CBW
  SHL     AX,1
  MOV     SI,AX
  SHL     AX,3                      {&CK-}
  ADD     AX,CX
  ADD     AX,WORD PTR [SI.SPFELD]   {&CK-}
  SHL     AX,2
  MOV     BX,AX
  LES     DI,DWORD PTR [BX.ALLOC]
  MOV     AX,WORD PTR [SI.RP]        {AX=neuer RP-Zeigerstand}
{ CMP     SI,[DIFF]
  JAE     @TESTRINC
  ADD     CL,CL
@TESTRINC:      }
  MOV     DX,1
  SHL     DX,CL
  TEST    word ptr [SI.rinc],DX
  JNZ     @NODEC
  SUB     AX,WORD PTR [SI.ASIZE]
  JB      @RETZERO
@NODEC:
{ CMP     AX,WORD PTR [SI.MAX]}     {&CK*: Original. Neue Grenze!}
  CMP     AX,32767                  {Obergrenze fÅr zuverlÑssige Vergleiche}
  JAE     @RETOVFL

{@CHKREPRO:                                    {&CK14:neue Zeile}
  MOV     CL,BYTE PTR [REPROWERT]
  TEST    CL,1
  JZ      @CHKDATA             {&CK5c:Label geÑndert}
  CMP     CL,3
  JNZ     @NOWAIT
  JNZ     @CHKDATA                 {&CK50}
  CMP     MWHelp_repwait,0         {&CK47}
  JE      @NOWAIT                  {&CK47}
  MOV     MWHelp_repwait,0         {&CK47}
  MOV     CX,WORD PTR [WAITS]
  MOV     BX,WORD PTR [WAITS.H]
@WAIT:
  SUB     CX,1
  SBB     BX,0
  MOV     DX,CX
  OR      DX,BX
  JNZ     @WAIT
  JMP     @NOWAIT
@CHKDATA:
{ MOV     CL,BYTE PTR [REPROWERT]               {0 1 2 7 5 3
  AND     CL,3              die FÑlle mit CL<>0 bei &CK48 werden nicht mehr
  INC     CX                durchlaufen, daher fÑllt gesamte CL-Berechnung weg
  SHR     CX,1                                                  }
  ADD     AX,2
  SUB     DI,2
@NODATA:
{ SHR     CX,1                                 {0 0 0 1 0 1}
  CMP     AX,WORD PTR [SI.WP]
  JA      @NODATA
  TEST    word ptr [SI.winc],DX
  JZ      @DATAOK
  CMP     AX,WORD PTR [SI.WP]
  JAE     @NODATA
@DATAOK:
  MOV     CL,0                            {&CK48}
  CMP     CL,1                          {&CK-:bis mov mstart}
  JNE     @NOWAIT
  MOV     [SKIP_INT],1
  MOV     BL,BYTE PTR [INIMTYP]
  XOR     BH,BH
  CMP     BYTE PTR [BX.EV_TIM], byte(interm)
  JNE     @NOWAIT
  MOV     [MSTART],1
@NOWAIT:

  CMP     AX,WORD PTR [SI.MAX]     {&CK*: Einschub fÅr Overflow!}
  JB      @NO_OVFL
  MOV     AX,WORD PTR [SI.MAX]
  SUB     AX,WORD PTR [SI.ASIZE]
@NO_OVFL:

  ADD     DI,AX
  MOV     AX,ES:[DI]
  MOV     CL,[MTYP]
  CMP     CL,zaehl
  JZ      @ZAEHLN
  CMP     CL,maus
  JZ      @MAUS
  CMP     CL,com_x
  JZ      @COM_X
  CMP     CL,u_met
  JNZ     @OTHER
  AND     AL,7FH
  SHR     AL,4
@COM_X:
  MOV     [VF],AL
  MOV     DX,ES:[DI+2]
  MOV     AL,DH
  MOV     DH,DL
  MOV     DL,AH
  CBW
  XCHG    DX,AX
  JMP     @MWEXIT
@OTHER:
  MOV     [VF],AH
  XOR     AH,AH
  CWD
  JMP     @MWEXIT
@RETOVFL:
  MOV     AX,WORD PTR [SI.MAX]
{ SUB     AX,WORD PTR [SI.ASIZE]        {&CK*:neu}
  MOV     WORD PTR [SI.RP],AX
{ JMP     @NOWAIT                       {&CK*:neu}
@RETZERO:
  XOR     AX,AX
  JMP     @MWDONE
@MAUS:
  CWD
  JMP     @MWEXIT
@ZAEHLN:
  CWD
  CMP     BYTE PTR [DIFF],0
  JNZ     @MWEXIT
@MWDONE:
  XOR     DX,DX
@MWEXIT:
end;


procedure mitt(n: real); export;
begin
  MEAN:=round(n);
end;

function convert(a: longint): real;
begin
  case (MTYP) of
    zaehl, bitein, maus:
      convert:=a;
    u_met: if (HIRES=0) then convert:=a*vff[VF]
                        else convert:=a*5.0/1000*vffhi[VF];
    com_x: convert:=a*exp(-2.302585092994046*VF);    { ln 10 }
  end;
end;

function mes_wp(kanal: real): real; export;
begin
{
  if (OVFLAG=0) and ovmsgflag then begin
     run_error(e_ovfl);
     dec(ovmsgflag);
  end;
}
  IF (kanal>=1) and (kanal<=maxfeld)                    {&CK-}
    THEN mes_wp:=convert(MWHELP(round(kanal)))          {&CK-}
    ELSE run_error(e_maxfeld);                            {&CK-}
end;


function mes_w: real; export;
begin
  mes_w:=mes_wp(1);
end;


procedure ausg_p(v,kanal: real); export;

begin
  mes_r(round(kanal));
  v:=convert(MWHELP(round(kanal)))              {&CK30:aktiviert ggf. Warten}
end;

procedure ausg(v: real); export;
begin
  ausg_p(v,1);
end;


{&Hei}
{ ver‰ndert von Marcus Heidkamp 03.05.99 }

{ N¸tzliche Routinen }
{ lege Datenbyte data an Baustein mit Kennung id an }
procedure OutData(id, data: byte);

const
  PC2Reset = 2;
  PC2Set = 6;

begin
  if Reprowert > 0 then exit;

  port[BASE + p_A_O] := id;
  port[BASE + p_C] := PC2Reset;
  port[BASE + p_A_O] := data;
  port[BASE + p_C] := PC2Set;
end;

{ rechteck generator }
procedure OutCntSelect(data: byte);

const
  CntSelectID = $44;

begin
  data := (data AND $7F) OR RELAISBIT;
  OutData(CntSelectID, data);
  LAST_ID := data AND $7F;
end;

{ Square schaltet Counter Cc (c = 1 oder 2) als Untersetzer f¸r den Quartz }
procedure Square(c: byte; n: word);

begin
  if Reprowert > 0 then exit;
  if (c < 1) OR (c > 2) then exit;

  port[BASE + ctl3] := $36 OR (c SHL 6);
  port[BASE + cnt3_0 + c] := Lo(n);
  port[BASE + cnt3_0 + c] := Hi(n);
End;

{ f_generator schaltet C2 (evtl. C1) als Rechtecksgenerator mit Frequenz f [Hz] }
{ eigentlich wird C2/C1 als Frequenzteiler des Quartz' benutzt }
procedure f_generator(f: real); export;

const
  f0 = 1E6;

var
  r: Real;
  bDelta, Delta: Real;
  n1, n2: Word;
  bn1, nMax: Word;
  l: LongInt;

begin
  if f < 1E-4 then f := 1E-4;

  r := f0 / f;
  { Nur ein Counter nˆtig? }
  if r < 65536.5 then begin
    { Ja! 0 == 65536 }
    if r >= 65535.5 then
      n1 := 0
    else
      n1 := Round(r);

    { Teiler 1 liefert konstanten Output }
    if n1 = 1 then Inc(n1);

    Square(2, n1);
    OutCntSelect(LAST_ID OR $40); { PA6 auf H: CLK C2 kommt vom Quartz }
  end
  else begin { brauchen beide Untersetzer }
    l := Trunc(r / 65536.0); { angenommen ein Untersetzer arbeitet voll }
    if (l > 65536) then begin { gibt es immer noch ‹berlauf? }
      Square(1, 0);
      Square(2, 0);
      { PA6 auf L, PA1 auf H: Quartz geht auf CLK C1, CLK C2 ist Ausgang von C1 }
      OutCntSelect((LAST_ID OR $02) AND $BF);
      Exit;
    end
      else n1 := l; { kein ‹berlauf mehr mˆglich }

    { maximalen Teiler berechnen }
    nMax := Trunc(Sqrt(r)) + 1;

    { Teiler muﬂ mind. 2 sein (s.o.) }
    if n1 < 2 then n1 := 2;
    { und f¸r C1 ausserdem gerade }
    if Odd(n1) then Inc(n1);
    { noch kein Minimum bestimmt => bDelta ist groﬂ }
    bDelta := 1E38;

    { bestimme optimale Teiler, d.h. n1 gerade und minimal => n2, und Fehler minimal }
    while (n1 <= nMax) do begin
      n2 := Round(r / n1);

      { Achtung: Mˆglicher ‹berlauf, wenn nicht so implementiert! }
      Delta := n1;
      Delta := Abs(r / (Delta * n2) - 1); { relativer Fehler }

      { neues Minimum? }
      if (Delta < bDelta) then begin
        bn1 := n1; { Bestwert merken }
        bDelta := Delta; { und Fehler }
        if bDelta = 0 then n1 := nMax; { besser geht es nicht! }
      end;

      n1 := n1 + 2;
    end;

    n2 := Round(r / bn1);

    Square(1, bn1);
    Square(2, n2);
    { PA6 auf L, PA1 auf H: Quartz geht auf CLK C1, CLK C2 ist Ausgang von C1 }
    OutCntSelect((LAST_ID OR $02) AND $BF);
  end;
end;

{ Spannungs-Frequenz-Wandler aktivieren f¸r i <> 0 }
procedure u_f(i: Integer); export;

begin
  if Reprowert > 0 then exit;

  if i <> 0 then
    LAST_ID := LAST_ID OR $08 {PA3 => 3. bit => 8}
  else
    LAST_ID := LAST_ID AND $77; { NOT 8, RELAISBIT (PA7) maskieren (wird in IDOUT mit XOR gesetzt) }

  asm
    MOV  DX, BASE.p_ctl  { 8255 Basisaddressse }
    MOV  AL, p_MODE      { Betriebsmode programmieren }
    CALL OUT_DX_AL_1S

    MOV  AH, [LAST_ID]   { zuletzgespeicherten wert des '574 Latches lesen }
    CALL PC2_IDOUT       { Latch neu schreiben }
  end;
end;

{ Schrittmotorsteuerung }

{ schritt_warte setzt die Wartezeit f¸r die Motorrelaxation }
{ f ist Faktor zur normalen (d.h. konservativen), rechnerabh‰ngigen Wartezeit }
{ f = 1 bedeutet Standardeinstellung, f = 0.5 halbe Wartezeit, etc. }
procedure schritt_warte(f: real); export;

begin
  ST_WAIT := round(U_WAIT * f);
end;

procedure StWait;

var
  i, j, k: integer;

begin
  if (Reprowert = 1) OR (Reprowert = 5) then exit;

  j := 0;
  for i := 1 to ST_WAIT do begin
    for k := 1 to 50 do
      j := 1 - j;
  end;
end;

procedure OutStepper(data: byte);
const
  StepperID = $48;
begin
  OutData(StepperID, data);
end;

const
  ST_NCLOCK = $01;
  ST_NRESET = $02;
  ST_CW     = $04;
  ST_HALF   = $08;
  ST_NFGEN  = $10;

  ST_DEFAULT = ST_NFGEN OR ST_NCLOCK OR ST_NRESET;

procedure StReset;

begin
  { Vollschrittmodus! }
  { Reset: L -> H }
  OutStepper(ST_DEFAULT XOR ST_NRESET XOR ST_HALF);
  OutStepper(ST_DEFAULT);
end;

{ schritt macht Abs(n) Schritte im Uhrzeigersinn (n > 0) oder gegen den Uhrzeigersinn (n < 0) }
{ (h‰ngt nat¸rlich von der externen verdrahtung ab) }
procedure schritt(n: integer); export;

var
  i: integer;
  dir: byte;

begin
  if n = 0 then exit;

  if (n < 0) then
    dir := 0
  else
    dir := ST_CW;

  for i := 1 to Abs(n) do begin
    OutStepper(ST_DEFAULT XOR ST_NCLOCK XOR dir);
    StWait;
    OutStepper(ST_DEFAULT XOR dir);
    StWait;
  end;
end;

{ auto_schritt schaltet die Schrittmotorsteuerung auf den Funktionsgenerator }
{ n = 0 schaltet ab, n > 0 im Uhrzeigersinn, n < 0 entgegen }
procedure auto_schritt(n: integer); export;

begin
  if n > 0 then begin
    OutStepper(ST_NRESET OR ST_CW);
    Exit;
  end;

  if n < 0 then begin
    OutStepper(ST_NRESET);
    Exit;
  end;

  OutStepper(ST_DEFAULT);
end;

{ Spannungsgenerator }

procedure u_generator(u: real; k: integer); export;

const
  IdDAC: Array[1..2] of Byte = ($41, $42);

var
  DACValue: Word;

begin
  { Ung¸ltige Kanalnummer? }
  if (k < 1) OR (k > 2) then exit;

  { DAC benˆtigt 12 bits: die unteren 8 bits werden in BITS gespeichert, die oberen 8 in HIBITS }
  { Ob der DAC uni- (d.h. 0..+10V) oder bipolar (d.h. -10..+10V) arbeitet wird durch Jumper festgelegt }
  { Daher: Benutzer gibt Spannung in Volt an! Falls negativ und DAC in unipolarmodus: Betrag wird ausgegeben }
  { DACWert = 4095/2 * (Spannung[V]/10[V] + 1)  s. MAXIM Datenblatt s. 9-36 Table 5 }

  DACValue := Round(2047.5 * (u / 10.0 + 1.0)); { Compiler sollte die Konstanten optimieren }

  { Lobye mittels OutData ausgeben (PC0 = L, PC1 = H) }
  OutData(IdDAC[k], Lo(DACValue));

  if Reprowert > 0 then exit;
  { High nibble muﬂ extra programmiert werden: }
  { High nibble <=> PC1 = 0, PC0 = 1, wird aber erst sp‰ter angelegt, um nicht Zwischenspannungen zu bekommen }
  { PC1 = PC0 = 1 => nur high nibble ¸bernehmen, DAC noch nicht starten }
  Port[BASE + p_C] := $07;                     { PC0, PC1, PC2 setzen }
  Port[BASE + p_A_O] := IdDAC[k];              { Kennung anlegen ... }
  Port[BASE + p_C] := $03;                     { PC2 H->L => DAC enabled }
  Port[BASE + p_A_O] := Hi(DACValue) AND $0F;  { High nibble anlegen }
  Port[BASE + p_C] := $01;                     { Jetzt PC1 = 0, PC0 = 1 => DAC starten }
  Port[BASE + p_C] := $05;                     { PC2 L->H }
  Port[BASE + p_C] := $06;                     { default }
end;

{ Bit-Ausgabe }
procedure bit_aus(b: byte); export;

const
  IdBitAus = $50;

begin
  OutData(IdBitAus, b);
end;

{ PB ist f¸r IRQ-Quelle verantwortlich (s. PAL ISA2/3.0), Jumper J1 richtig setzen! }
{ Wahrheitstabelle: (x = Redundanz) }
{ PB0  PB1  PB2     IRQ         }
{  H    x    x       H          }
{  L    H    x    TRIGGER       }
{  L    L    H    ISA3, PIN 17  }
{  L    L    L    TIMER B, OUT1 (Standard f¸r J1 oben) }

procedure IRQControl(b: byte);

begin
  if Reprowert > 2 then exit;           {&CK49}

{$ifdef IONEU}
  b := b AND $F7;       { PB3 fest auf Lo verdrahtet wg. Kennung IONEU/IOALT }
  b := b OR  $10;       { PB4 fest auf Hi verdrahtet wg. Kennung IONEU/IOALT }
  Port[BASE + p_B] := b;
{$endif}
end;
{&Hei}

procedure les; export;
begin
end;

function SPHELP(n,kanal: word): longint; assembler;
asm
  MOV     CX,[kanal]
  DEC     CX
  MOV     AL,[MTYP]
  CMP     AL,maus
  JNE     @CBW
  MOV     AL,maus
@CBW:
  CBW
  SHL     AX,1
  MOV     SI,AX
  SHL     AX,3
  ADD     AX,CX
  SHL     AX,2
  XCHG    BX,AX
  LES     DI,DWORD PTR [BX.ALLOC]

  MOV     AX,WORD PTR [SI.ASIZE]
  MOV     CX,[n]
  DEC     CX
  MUL     CX
  CMP     AX,WORD PTR [SI.MAX]
  JAE     @RETZERO
  ADD     DI,AX
  MOV     AX,ES:[DI]
  MOV     CL,[MTYP]
  CMP     CL,zaehl
  JZ      @ZAEHLN
  CMP     CL,maus
  JZ      @MAUS
  CMP     CL,com_x
  JZ      @COM_X
  CMP     CL,u_met
  JNZ     @OTHER
  AND     AL,7FH
  SHR     AL,4
@COM_X:
  MOV     [VF],AL
  MOV     DX,ES:[DI+2]
  MOV     AL,DH
  MOV     DH,DL
  MOV     DL,AH
  CBW
  XCHG    DX,AX
  JMP     @MWEXIT
@OTHER:
  MOV     [VF],AH
  XOR     AH,AH
  CWD
  JMP     @MWEXIT
@RETZERO:
  XOR     AX,AX
  JMP     @MWDONE
@MAUS:
  CWD
  JMP     @MWEXIT
@ZAEHLN:
  CWD
  CMP     BYTE PTR [DIFF],0
  JNZ     @MWEXIT
@MWDONE:
  XOR     DX,DX
@MWEXIT:
end;

function sp_w(n,kanal: real): real; export;
begin
  IF (kanal>=1) and (kanal<=maxfeld)                    {&CK-}
    THEN sp_w:=convert(SPHELP(round(n),round(kanal)))
    ELSE run_error(e_maxfeld);                            {&CK-}
end;

procedure nomess_verzoegerung; export; assembler;        {&CK9f:neue Prozedur}
  asm
    CMP     Ausg_verzoegern,1
    JNE     @DONE
    MOV     CX,WORD PTR [WAITS]
    MOV     BX,WORD PTR [WAITS.H]
    ADD     BX,BX
    ADD     BX,BX
  @WAIT:
    SUB     CX,1
    SBB     BX,0
    MOV     DX,CX
    OR      DX,BX
    JNZ     @WAIT
  @DONE:
  end;


procedure ORIGINAL; export;          {&CK:neue Prozedur}
begin
  if REPROWERT=3 THEN REPROWERT:=7;  {ohne Karte}
  if REPROWERT<3 THEN
    BEGIN
      REPROWERT:=0;
      ausg_verzoegern:=0;
    END;
end;

procedure REPRO; export;         {&CK:neue Prozedur}
begin
  if REPROWERT>3 THEN REPROWERT:=3;  {ohne Karte}
  if REPROWERT<3 THEN
    BEGIN
      REPROWERT:=2;
      ausg_verzoegern:=1;
    END;
end;

procedure init_mes(t_dil: real; reprow: byte); export;
var
  f: file;
  m: mestyp;
  i, a: word;
{$IFDEF windows}
  buf: array[0..39] of char;
{$ENDIF}
tempdir: array[0..255] of char;
tempdirs: string;
begin
  REPROWERT:=reprow;
  fdebug:=0;                            {&?&CK-}
  asm
    MOV    DX,BASE.p_ctl
    MOV    AL,80H
    OUT    DX,AL
    MOV    AL,0C2H
    OUT    DX,AL
    MOV    DL,p_B
    IN     AL,DX
{$IFDEF IONEU}
    CMP    AL,15            {IONEU: IN=0FH,       tatsÑchlich 15  -> OKAY}
{$ELSE}
    AND    AL,38H           {IOALT: IN AND 38H=8, tatsÑchlich 206 -> OKAY}
    CMP    AL,8             {ohne Karte:          tatsÑchlich 255 -> NOT OK}
{$ENDIF}
    JZ     @BOARDOK     {diese Zeile ausklammern, dann gilt:keine Karte!}
    MOV    AL, 7
    SUB    AL, [REPROWERT]
    SUB    AL, [REPROWERT]
    MOV    [REPROWERT], AL
    JMP    @BOARDDONE
@BOARDOK:
{   CMP    [REPROWERT],0          {&CK50:falsche Zeile!}
{   JNE    @BOARDDONE             {&CK50:falsche Zeile!}
    MOV    DL,p_ctl
    MOV    AL,p_MODE
    OUT    DX,AL
    MOV    AH,00110000B         {17.2.:wieder rein}
    CALL   PC2_IDOUT{}
@BOARDDONE:
  end;
{                         F9(Orig)   F10(Repro)  F11(Modell)
 Reprowert: mit  Karte       0           2           1
            ohne Karte       7 (3)       3           5 (1)   (frÅhere Werte)}


  IF (t_dil<1e-3) THEN DILAT:=1.0 else DILAT:=t_dil;
  if (REPROWERT AND 6)=2 then ausg_verzoegern:=1 else ausg_verzoegern:=0; {&CK9c:neue Zeile}
  DIFF:=0;
  MAUSMODUS:=Kein;
  MAUS_UNSICHTBAR:=0;
  SONARANZ:=0; ECHOANZ:=0; SETZE_KANALTAB;
  TRIG1ST:=0;
  TRIGSTART:=0;
  TRIGV:=0;
  INTT:=0;
  SCHAN:=0; ECHAN:=0;
  SCHAN_UMW:=16; ECHAN_UMW:=1;   {&CK30}
  RELAISBIT:=0;
  SPLITIRQ:=0;
  SETQUARZ:=0;
  U_WAIT:=round(cpuspeed/3400);   {&CK43}
  USERWAIT:=U_WAIT;               {&CK43}
{&Hei}
{ ver‰ndert von Marcus Heidkamp 21.05.99 }
  ST_WAIT := U_WAIT;
  IRQControl(0);
{$IFDEF IONEU}                    {&CK44}
  StReset;
{$ENDIF}                          {&CK44}
{&Hei}
  SKIP_INT:=0;
  MSTART:=1;
  MEAN:=1;
  ovmsgflag:=true;
  OVFLAG:=$FFFF;
  fillchar(EV_TIM,sizeof(EV_TIM),event);
  fillchar(ALLOC,sizeof(ALLOC),0);
  fillchar(RP,sizeof(RP),0);
  fillchar(WP,sizeof(WP),0);
  fillchar(RINC,sizeof(RINC),0);               {&CK-}
  fillchar(WINC,sizeof(WINC),0);               {&CK-}
  fillchar(SpFeld,sizeof(SpFeld),0);           {&CK-}
  fillchar(ini,sizeof(ini),false);
  fillchar(iniX,sizeof(iniX),false);
  for m:=zaehl to lasttyp do kan_zahl[m]:=1;   {&CK-}
  kan_zahl[maus]:=2;                           {&CK53: Korrektur fÅr vorb()}
  fillchar(VERST,sizeof(VERST),$30);           {&CK-:wegen neuer Feldgrî·e}
  fillchar(VERST,sizeof(VERST),0);             {&CK31:fÅr h_aufl}
  HIRES:=1;                                    {&CK31}
  st:=0;
  bi_p;
  f_laenge(1);
  CLOCKS:=trunc(cpuspeed*5.9);{frÅher: fest auf 4 500 000;}       {&CK42}{&CK47}
  Prg_dt:=0.1;                                  {CK9d:neue Zeile}
  WAITS:=round(Prg_dt*DILAT*CLOCKS);            {CK9e:neue Zeile}
  fillchar(comini,sizeof(comini),0);

{$IFDEF windows}
  fillchar(comhandle,sizeof(comhandle),$FF);

  getwindowsdirectory(tempdir, 256);
  TempDirS:=StrPas (TempDir);
  if copy(TempDirS,Length(TempDirS),1)<>'\' then TempDirS:=TempDirS+'\';
  tmpfile:=TempDirS+'PAKTemp\';

  errfile:=tmpfile+errname;
  tmpfile:=tmpfile+tmpname;
{$ENDIF}
  GetClipCursor(Mausfenster);
  IF  ((Reprowert=0) OR (Reprowert=7)) THEN
    with Mausfenster do begin left  :=-32768;             {&CK42}
                              right := 32767;
                              top   :=-32768;
                              bottom:= 32767; end;
  assign(f,tmpfile);
  reset(f,1);
  if (ioresult=0) then begin
     blockread(f,LESMAX,2*(ord(lasttyp)+1));         {&CK8b: jetzt LESMAX}
     for m:=zaehl to lasttyp do begin
       IF LESMAX[m]>MAX[m] THEN MAX[m]:=LESMAX[m];   {&CK-:nîtig bei f_laenge(>1)}
       blockread(f,a,2);
       if a=1 then a:=8;                        {&CK-}
       if (a<>0) then begin
          ini[m]:=true;
          st:=1;
          for i:=1 to maxfeld do begin
            getmem(ALLOC[m,i],MAX[m]);               {&CK11: bleibt   MAX}
            if i<=a then blockread(f,ALLOC[m,i]^,LESMAX[m]);      {&CK-}
            end;
          for i:=maxfeld+1 to a do blockread(f,ALLOC[m,maxfeld]^,LESMAX[m]);      {&CK-}
        end;
     end;
     a:=ioresult;				{&CK12a: Zeile eingefÅgt}
     close(f);
     a:=ioresult;				{&CK12b: Zeile eingefÅgt}
  end
  else  for m:=zaehl to lasttyp do MAX[m]:=maxmes*ASIZE[m]; {&CK-:ohne Vorbelegung Absturz, wenn keine Karte vorhanden!}

  OLDINT:=@INT_H;
  xint;
  SELECT :=ofs (NUL);                    {&CK13: neue Zeile}
  ISELECT:=ofs (NUL);                    {&CK13: neue Zeile}
end;

procedure lese_selektiv (name:string; dateikanal,feldkanal:integer); export;
var h_p:pointer;
    f: file;
    m: mestyp;
    i, a: word;
begin
  assign(f,name);
  reset(f,1);
  if (ioresult=0) then begin
     blockread(f,LESMAX,2*(ord(lasttyp)+1));         {&CK8b: jetzt LESMAX}
     for m:=zaehl to lasttyp do begin
       IF LESMAX[m]>MAX[m] THEN MAX[m]:=LESMAX[m];   {&CK-:nîtig bei f_laenge(>1)}
       blockread(f,a,2);
       if a=1 then a:=8;                        {&CK-}
       if (a<>0) then begin
          ini[m]:=true;
          st:=1;
          if alloc[m,feldkanal]=nil then getmem(ALLOC[m,feldkanal],MAX[m]);
          getmem(h_p, lesmax[m]);
          for i:=1 to maxfeld do
            if i<=a then
              if i=dateikanal then blockread(f,ALLOC[m,feldkanal]^,LESMAX[m])
                              else blockread(f,h_p^               ,LESMAX[m]);      {&CK-}
          for i:=maxfeld+1 to a do blockread(f,h_p^,LESMAX[m]);      {&CK-}
          freemem(h_p, lesmax[m]);
        end;
     end;
     a:=ioresult;				{&CK12a: Zeile eingefÅgt}
     close(f);
     a:=ioresult;				{&CK12b: Zeile eingefÅgt}
  end
end;

procedure init_meas(t_dil: real; reprow: byte);
begin
  init_mes(t_dil,reprow);
end;

procedure deinit_mes; export;
var
  f: file;
  m: mestyp;
  i, a: word;
begin
  xint;                         {&CK-: an Beginn verlegt}
  assign(f,tmpfile);
  rewrite(f,1);
  if (ioresult=0) then begin
     blockwrite(f,MAX,2*(ord(lasttyp)+1));
     for m:=zaehl to lasttyp do begin
       a:=ord(ALLOC[m,1]<>nil)*maxfeld;         {&CK-}
       blockwrite(f,a,2);
       if (a<>0) then
          for i:=1 to maxfeld do
            blockwrite(f,ALLOC[m,i]^,MAX[m]);
     end;
     a:=ioresult;				{&CK12c: Zeile eingefÅgt}
     close(f);
     a:=ioresult;				{&CK12d: Zeile eingefÅgt}
 end;
  for m:=zaehl to lasttyp do
    if (ALLOC[m,11]<>nil) then
       for i:=1 to maxfeld do freemem(ALLOC[m,i],MAX[m]);
{$IFDEF windows}
  for i:=1 to 4 do
    if (comhandle[i]<>$FFFF) then CloseComm(comhandle[i]);
{$ENDIF}
      {&CK*: Warnung, falls Ende der Messung nicht gesspeichert werden konnte}
    if reprowert<3 then begin LAST_ID:=48; relais(0); end;
    if (reprowert=0) OR (reprowert=7) then
    for m:=zaehl to lasttyp do
      if rp[m]>=max[m] then
        begin
          warnung(w_data_overflow);
          m:=lasttyp;
        end;
    clipcursor(NIL);                               {&CK42}
end;

procedure deinit_meas;
begin
  deinit_mes;
end;

procedure warnung(txt:string);
var
  f: text;
begin
  assign(f,errfile);
  rewrite(f);
  writeln(f,'PAKMESS.DLL recognized:');
  writeln(f,'Warnung');
  writeln(f,'{P  00}'+txt);
  close(f);
  postmessage(hwnd(-1), wm_user+5{wm_pakma_endmess}, 0, 0);
  halt;
end;

procedure run_error(txt:string);
var
  f: text;
begin
  assign(f,errfile);
  rewrite(f);
  writeln(f,'PAKMESS.DLL recognized:');
  writeln(f,'Error in Interface Control');
  writeln(f,'{P   0}'+txt);
  close(f);
  deinit_mes;
  postmessage(hwnd(-1), wm_user+5{wm_pakma_endmess}, 0, 0);
  halt;
end;

function curr_reprowert:byte; export;   {&CK-:öbergabe DLL-Variable an Unit}
begin
  case reprowert of
  5:   curr_reprowert:=1;       {Modell, ohne Karte}
  7:   curr_reprowert:=0;       {Original, ohne Karte}
  else curr_reprowert:=reprowert;
  end;
end;



function Systemzeit:longint;export;
var lp:ttimerinfo;
begin
  lp.dwsize:=sizeof(lp);
  timercount(@lp);
  Systemzeit:=lp.dwmsThisVm;
end;

function  cpuspeed:longint;             {&CK42}
var zeit1,zeit2:longint;
begin
  zeit1:=systemzeit;
  asm
    MOV     CX,0 {WORD PTR [WAITS]}
    MOV     BX,40 {WORD PTR [WAITS.H]}
  @CPUWAIT:
    SUB     CX,1
    SBB     BX,0
    MOV     DX,CX
    OR      DX,BX
    JNZ     @CPUWAIT
{   STI}
  end;
  zeit2:=systemzeit;
  cpuspeed:=trunc(45e7/(zeit2-zeit1));
end;

function arctan2__intern(Y, X: extended): extended; assembler;
asm
FLD Y
FLD X
FPATAN
FWAIT
end;

function arctan2__(y, x:real): real; export;
begin
  arctan2__ := arctan2__intern(y, x);
end;

{englischsprachige Prozedurdeklarationen. Nur zur KompatibilitÑt mit Ñlteren
PPAKMES.TPU notwendig. Neuere englische Deklarationen stehen NUR noch in PPAKMES}

procedure meas_s(kanal: real); export;    begin  mes_r(kanal);           end;
procedure meas_p(kanal: real); export;    begin  mes_p(kanal);           end;
procedure meas; export;                   begin  mes;                    end;
function meas_vp(kanal:real):real;export; begin  meas_vp:=mes_wp(kanal); end;
function meas_v: real; export;            begin  meas_v:=mes_w;          end;
procedure meas_wait(w: real); export;     begin  mes_warte(w);           end;
procedure count; export;                  begin  zaehlen;                end;
procedure bit_out(b: byte); export;       begin  bit_aus(b);             end;
procedure bit_in; export;                 begin  bit_ein;                end;
procedure outp_p(v,kanal: real); export;  begin  ausg_p(v,kanal);        end;
procedure outp(v: real); export;          begin  ausg(v);                end;
procedure stepping(s: string; dt: real); export; begin  s_folg(s,dt);    end;
procedure f_length(n: real); export;      begin  f_laenge(n);            end;
procedure many_field; export;             begin  m_feld;                 end;
procedure prepare(feld: real); export;    begin  vorb(feld);             end;
procedure m_range(v,kanal: real); export; begin  m_bereich(v,kanal);     end;
procedure auto_range(kanal: real);export; begin  auto_bereich(kanal);    end;
procedure for_back; export;               begin  vor_rueck;              end;
procedure hi_res; export;                 begin  h_aufl;                 end;
procedure average(n: real); export;       begin  mitt(n);                end;
procedure reading; export;                begin  les;                    end;
function mem_v(n,kanal: real): real; export; begin mem_v:=sp_w(n,kanal); end;
procedure serial(com, baud, par, data, stop: word; cini: inistr); export;
                     begin  seriell(com,baud,par,data,stop,cini);        end;
{&Hei 03.05.99}
procedure step_wait(f: real); export; begin schritt_warte(f); end;
procedure step(n: integer); export; begin schritt(n); end;
procedure auto_step(n: integer); export; begin auto_schritt(n); end;
{&Hei}

exports
 init_mes            index  1,
 deinit_mes          index  2,
 gloesch             index  3,
 zaehlen             index  4,
 count               index  5,
 u_meter             index  6,
 mes_warte           index  7,
 meas_wait           index  8,
 u_generator         index  9,
 rs232               index 10,
 bit_aus             index 11,
 bit_out             index 12,
 bit_ein             index 13,
 bit_in              index 14,
 sonar               index 15,
 relais              index 16,
 uni_p               index 17,
 bi_p                index 18,
 h_aufl              index 19,
 hi_res              index 20,
 m_bereich           index 21,
 m_range             index 22,
 auto_bereich        index 23,
 auto_range          index 24,
 seriell             index 25,
 serial              index 26,
 trig                index 27,
 s_folg              index 28,
 stepping            index 29,
 vorb                index 30,
 prepare             index 31,
 f_laenge            index 32,
 f_length            index 33,
 m_feld              index 34,
 many_field          index 35,
 vor_rueck           index 36,
 for_back            index 37,
 ausg_p              index 38,
 outp_p              index 39,
 ausg                index 40,
 outp                index 41,
 mes                 index 42,
 mes_p               index 43,
 mes_r               index 44,
 meas                index 45,
 meas_p              index 46,
 meas_s              index 47,
 mitt                index 48,
 average             index 49,
 mes_w               index 50,
 mes_wp              index 51,
 sp_w                index 52,
 meas_v              index 53,
 meas_vp             index 54,
 mem_v               index 55,
 les                 index 56,
 reading             index 57,
 recalc_Waits        index 58,
 mess_weiter         index 59,
 mess_warten         index 60,
 nomess_verzoegerung index 61,
 remove_errfile      index 62,
 curr_reprowert      index 63,
 echo                index 64,                  {&CK*}
 original            index 65,
 repro               index 66,
 n_aufl              index 67,
{SetzeMaus            index 72,}
Maus_Mes             index 73,
MausSichtbar         index 74,
MausUnsichtbar       index 75,
mauszaehlen          index 76,
sonarclick           index 77,
Systemzeit           index 78,
Akt_Maus_St          index 79,
mausort              index 80,
lese_selektiv        index 81,
{&Hei}
{ ver‰ndert von Marcus Heidkamp 03.05.99 }
u_f                  index 82,
schritt_warte        index 83,
step_wait            index 84,
schritt              index 85,
step                 index 86,
auto_schritt         index 87,
auto_step            index 88,
f_generator          index 89,
arctan2__            index 90;

begin
end.
