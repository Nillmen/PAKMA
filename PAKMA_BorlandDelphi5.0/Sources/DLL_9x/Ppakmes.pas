{29.2.96 : jetzt nur noch Import-Unit fr PAKMESS.DLL}

unit PPAKMES;

interface
{ $ define fra}
type
  inistr = string[20];
  wordarray = array[0..40] of word;   {ohne Funktion, nur zum Debuggen}

const
{$IFNDEF windows}
  tmpfile = 'D:\MESTMP';
  errfile = 'D:\T.ERR';
{$ELSE}
  tmpname = 'MESTMP';
  errname = 'T.ERR';            {&CK-}
{%PK Pakma.ini auf Pakma.ini umbenannt}
{$ifdef usa}        inifile = 'PAKMA_E.INI';
{$else} {$ifdef fra}inifile = 'PAKMA_F.INI';
{$else}             inifile = 'PAKMA.INI';
{$endif}{$endif}
{$ENDIF}

const
  waage = #27'P'#13#10;
  multimeter = '';
  pNO = 0;
  pODD = 1;
  pEVEN = 3;

Var
  letzte_zyklus_zeit:LongInt;


function arctan2__(y, x:real):real;
procedure schritt(n: integer);
procedure init_mes(t_dil: real; reprow: byte);
procedure deinit_mes;
procedure gloesch;
procedure zaehlen;
procedure count;                                            {= s.o.}

procedure u_meter;
procedure mes_warte(w: real);
procedure meas_wait(w: real);                               {= s.o.}

procedure u_generator(u: real; k: integer);
procedure rs232(com: word);
procedure bit_aus;
procedure bit_out;                                          {= s.o.}
procedure bit_ein;
procedure bit_in;                                           {= s.o.}

procedure sonar(i: real);
procedure echo(i: real);
procedure relais(i: integer);
procedure uni_p;
procedure bi_p;
procedure h_aufl;
procedure hi_res;                                           {= s.o.}
procedure h_def;                                            {= s.o.}
procedure n_aufl;
procedure lo_res;                                           {= s.o.}
procedure b_def;                                            {= s.o.}
procedure m_bereich(v: real; kanal: real);
procedure m_range(v: real; kanal: real);                    {= s.o.}
procedure m_domain(v: real; kanal: real);                   {= s.o.}

procedure auto_bereich(kanal: real);
procedure auto_range(kanal: real);                          {= s.o.}
procedure auto_domain(kanal: real);                         {= s.o.}

procedure seriell(com, baud, par, data, stop: word; cini: inistr);
procedure serial(com, baud, par, data, stop: word; cini: inistr);
procedure trig(t: string);
procedure s_folg(s: string; dt: real);
procedure stepping(s: string; dt: real);                    {= s.o.}
procedure suivant (s: string; dt: real);                    {= s.o.}

procedure vorb(feld: real);
procedure prepare(feld: real);                              {= s.o.}

procedure f_laenge(n: real);
procedure f_length(n: real);                                {= s.o.}

procedure m_feld;
procedure many_field;                                       {= s.o.}
procedure vor_rueck;
procedure for_back;                                         {= s.o.}

procedure ausg_p(v: real; kanal: real);
procedure outp_p(v: real; kanal: real);                     {= s.o.}
procedure ausg(v: real);
procedure outp(v: real);                                    {= s.o.}
procedure pakmess_mes;
procedure pakmess_mes_p(kanal: real);
procedure pakmess_mes_r(kanal: real);
procedure pakmess_meas;                                     {= s.o.}
procedure pakmess_meas_p(kanal: real);                      {= s.o.}
procedure pakmess_meas_s(kanal: real);                      {= s.o.}
procedure mitt(n: real);
procedure average(n: real);                                 {= s.o.}
function  mes_w: real;
function  mes_wp(kanal: real): real;
function  sp_w(n,kanal: real): real;
function  meas_v: real;                                     {= s.o.}
function  meas_vp(kanal: real): real;                       {= s.o.}
function  mes_v: real;                                      {= s.o.}
function  mes_vp(kanal: real): real;                        {= s.o.}

function  mem_v(n,kanal: real): real;
procedure les;                                      {noch nicht implementiert}
procedure reading;                                          {= s.o.}
procedure recalc_Waits (t_dil:real);     {&CK-}
procedure mess_weiter;                   {&CK3a: neue Prozedur}
procedure mess_warten;                   {&CK3b: neue Prozedur}
procedure nomess_verzoegerung;           {&CK9a: neue Prozedur}
procedure remove_errfile;                {&CK-}
function  reprowert: byte;               {frhere Variable}
procedure repro;
procedure original;

Procedure Warte_Sek (zeit:real);
Procedure Wait_Sec (time:real);
{Warte für Sekunde, Oliver Gößwein + Vu Phan, 30-5-1997}
{Function TAGESZEIT: real;
{Function DAYTIME: real;
{procedure SetzeMaus (x,y:Integer);}
Procedure Maus_Mes;
Procedure MausSichtbar;
Procedure MausUnsichtbar;
Procedure Mauszaehlen;
Procedure Mausort;
procedure sonarclick(a,b,c,d,e,f,g:integer);
function Systemzeit:longint;
function Akt_Maus_St:longint;
{Function Zykluszeit (dt:real): real;
procedure Init_Zykluszeit;}
procedure lese_selektiv (name:string; dateikanal,feldkanal:integer);

{&og 203 sounderweiterung für pakma}
procedure wave (name:String; modus:byte);
procedure mes;


implementation
uses windos, winprocs;

procedure schritt(n: integer); external 'PAKMESS';
procedure init_mes(t_dil: real; reprow: byte); external 'PAKMESS';
procedure deinit_mes;                          external 'PAKMESS';
procedure gloesch;                             external 'PAKMESS';
procedure zaehlen;                             external 'PAKMESS';
procedure count;                               external 'PAKMESS' name 'ZAEHLEN';


procedure u_meter;                             external 'PAKMESS';

procedure mes_warte(w: real);                  external 'PAKMESS';
procedure meas_wait(w: real);                  external 'PAKMESS' name 'MES_WARTE';


procedure u_generator(u: real; k: integer);    external 'PAKMESS';
procedure rs232(com: word);                    external 'PAKMESS';
procedure bit_aus;                             external 'PAKMESS';
procedure bit_out;                             external 'PAKMESS' name 'BIT_AUS';
procedure bit_ein;                             external 'PAKMESS';
procedure bit_in;                              external 'PAKMESS' name 'BIT_EIN';
procedure sonar(i: real);                      external 'PAKMESS';
procedure echo(i: real);                       external 'PAKMESS';
procedure relais(i: integer);                  external 'PAKMESS';
procedure uni_p;                               external 'PAKMESS';
procedure bi_p;                                external 'PAKMESS';
procedure h_aufl;                              external 'PAKMESS';
procedure hi_res;                              external 'PAKMESS' name 'H_AUFL';
procedure h_def;                               external 'PAKMESS' name 'H_AUFL';
procedure n_aufl;                              external 'PAKMESS';
procedure lo_res;                              external 'PAKMESS' name 'N_AUFL';
procedure b_def;                               external 'PAKMESS' name 'N_AUFL';

procedure m_bereich(v: real; kanal: real);     external 'PAKMESS';
procedure m_range(v: real; kanal: real);       external 'PAKMESS' name 'M_BEREICH';
procedure m_domain(v: real; kanal: real);      external 'PAKMESS' name 'M_BEREICH';

procedure auto_bereich(kanal: real);           external 'PAKMESS';
procedure auto_range(kanal: real);             external 'PAKMESS' name 'AUTO_BEREICH';
procedure auto_domain(kanal: real);            external 'PAKMESS' name 'AUTO_BEREICH';

procedure seriell(com, baud, par, data, stop: word; cini: inistr);external 'PAKMESS';
procedure serial(com, baud, par, data, stop: word; cini: inistr); external 'PAKMESS' name 'SERIELL';

procedure trig(t: string);                     external 'PAKMESS';
procedure s_folg(s: string; dt: real);         external 'PAKMESS';
procedure stepping(s: string; dt: real);       external 'PAKMESS' name 'S_FOLG';
procedure suivant(s: string; dt: real);        external 'PAKMESS' name 'S_FOLG';

procedure vorb(feld: real);                    external 'PAKMESS';
procedure prepare(feld: real);                 external 'PAKMESS' name 'VORB';

procedure f_laenge(n: real);                   external 'PAKMESS';
procedure f_length(n: real);                   external 'PAKMESS' name 'F_LAENGE';
procedure m_feld;                              external 'PAKMESS';
procedure many_field;                          external 'PAKMESS' name 'M_FELD';
procedure vor_rueck;                           external 'PAKMESS';
procedure for_back;                            external 'PAKMESS' name 'VOR_RUECK';

procedure ausg_p(v: real; kanal: real);        external 'PAKMESS';
procedure outp_p(v: real; kanal: real);        external 'PAKMESS' name 'AUSG_P';
procedure ausg(v: real);                       external 'PAKMESS';
procedure outp(v: real);                       external 'PAKMESS' name 'AUSG';
procedure pakmess_mes;                         external 'PAKMESS' name 'MES';
procedure pakmess_mes_p(kanal: real);          external 'PAKMESS' name 'MES_P';
procedure pakmess_mes_r(kanal: real);          external 'PAKMESS' name 'MES_R';
procedure pakmess_meas;                        external 'PAKMESS' name 'MES';
procedure pakmess_meas_p(kanal: real);         external 'PAKMESS' name 'MES_P';
procedure pakmess_meas_s(kanal: real);         external 'PAKMESS' name 'MES_R';
procedure mitt(n: real);                       external 'PAKMESS';
procedure average(n: real);                    external 'PAKMESS' name 'MITT';
function  mes_w: real;                         external 'PAKMESS';
function  mes_wp(kanal: real): real;           external 'PAKMESS';
function  sp_w(n,kanal: real): real;           external 'PAKMESS';
function  meas_v: real;                        external 'PAKMESS' name 'MES_W';
function  meas_vp(kanal: real): real;          external 'PAKMESS' name 'MES_WP';
function  mes_v: real;                         external 'PAKMESS' name 'MES_W';
function  mes_vp(kanal: real): real;           external 'PAKMESS' name 'MES_WP';

function  mem_v(n,kanal: real): real;          external 'PAKMESS';
procedure les;                                 external 'PAKMESS';     {noch nicht implementiert}
procedure reading;                             external 'PAKMESS' name 'LES';
procedure recalc_Waits (t_dil:real);           external 'PAKMESS';  {&CK-}
procedure mess_weiter;                         external 'PAKMESS';  {&CK3a: neue Prozedur}
procedure mess_warten;                         external 'PAKMESS';  {&CK3b: neue Prozedur}
procedure nomess_verzoegerung;                 external 'PAKMESS';  {&CK9a: neue Prozedur}
procedure remove_errfile;                      external 'PAKMESS';  {&CK-}
function  reprowert: byte;                     external 'PAKMESS' name 'CURR_REPROWERT';
procedure repro;                               external 'PAKMESS';  {&CK-}
procedure original;                            external 'PAKMESS';  {&CK-}
{procedure SetzeMaus (x,y:Integer);             external 'PAKMESS';}
Procedure Maus_Mes;                            external 'PAKMESS';
Procedure MausSichtbar;                        external 'PAKMESS';
Procedure MausUnsichtbar;                      external 'PAKMESS';
procedure Mauszaehlen;                         external 'PAKMESS';
procedure Mausort;                             external 'PAKMESS';
procedure sonarclick(a,b,c,d,e,f,g:integer);   external 'PAKMESS';
function Systemzeit:longint;                   external 'PAKMESS';
function Akt_Maus_St:longint;                  external 'PAKMESS';
function arctan2__;			       external 'PAKMESS';
procedure lese_selektiv (name:string; dateikanal,feldkanal:integer); external 'PAKMESS';
procedure mes;																 external 'PAKMESS';

Procedure Warte_Sek(zeit:real);
{Warte für Sekunde, Oliver Gößwein + Vu Phan, 30-5-1997}
var
   h1, m1, s1, hund1,h2, m2, s2, hund2: Word;
   dauer,zeit1,zeit2:longint;
 begin
   GetTime(h1,m1,s1,hund1);
   zeit1:=hund1+100*s1+m1*6000+h1*360000;
   repeat
      GetTime(h2,m2,s2,hund2);
      zeit2:=hund2+100*s2+m2*6000+h2*360000;
yield;
   until (zeit2>zeit1+zeit*100) or (zeit2<zeit1);
 end;

Procedure Wait_Sec (time:real);
begin
  Warte_Sek(time);
end;


{&og 203 sounderweiterung für pakma}
procedure wave (name:String; modus:byte);    external 'PAKMESS';


end.

