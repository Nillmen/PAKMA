{************************************************
 *             P A K M A  f¸r Windows           *
 *                                              *
 *               Unit PAKMAIN                   *
 ************************************************

 Diese Unit enth‰lt das Hauptfenster von PAKMA,
 das Objekt TPAKMA.}

unit PAKMAIN;
						 {$R PAKCUR.RES}
{$R PAKBMP.RES}

interface

uses Windows, SysUtils, Classes, Graphics, Forms, Controls, Menus,
	StdCtrls, Dialogs, Buttons, Messages, ExtCtrls, ComCtrls,
	msutils, fpakedit, pakconst, elemente, pakbalk, pakzeig, pakgraf, fpakrang, fpakvars, pakglob,
	ToolWin, printers, filectrl, ExtDlgs, messcom, fpakeing, CPort, fpakout, Grids,
	LZRW1, fpakeditErweiterung;

{winprocs,WinTypes,OWindows,ODialogs,Objects,BWCC,Strings,
		 PakConst,PakGlob,PakObj,PakArWin,PakDlg,PrnObj,Elemente,PakGraf,
		 PakEdit,PakRange,PakOut,msutils,commdlg,OStdDlgs,pakvars,win31,WinDos,shellapi;}


{&MS1: CONST mit Versionsnummer gelîscht}

const
	max_letzte_dateien = 5;{&SB61: neu}

	MAX_EBENEN = 255;
  MAX_EBENEN_GRUPPEN = 50;

type
	REbene = record
    Name: String[255];
		Sichtbar: boolean;
	end;

  PEbene = ^TEbene;
	TEbene = object(TObjectX)
		Daten: REbene;
		constructor Init(Name: string); overload;
		constructor Init(EbenenDaten: REbene); overload;
  end;

  REbenenGruppe = record
    Name: String[255];
    Ebenen: array[0..MAX_EBENEN] of Boolean;
	end;

	PEbenenGruppe = ^TEbenenGruppe;
	TEbenenGruppe = object(TObjectX)
		Daten: REbenenGruppe;
    constructor Init(Name: string); overload;
		constructor Init(EbenenGruppenDaten: REbenenGruppe); overload;
	end;

	twas_zuerst_laden = (cspakma, csvisedit, csfragen);
	tgitterposition = (gphinterallenelementen, gpvorallenelementen);

	Tpakmaform = class(TForm)
		MainMenu: TMainMenu;
		mdatei: TMenuItem;
		mneu: TMenuItem;
		moeffnen: TMenuItem;
		mmodulspeichern: TMenuItem;
		mfenster: TMenuItem;
		mhilfe: TMenuItem;
		N1: TMenuItem;
		mbeenden: TMenuItem;
		mueberlappend: TMenuItem;
		mnebeneinander: TMenuItem;
		mbearbeiten_standard: TMenuItem;
    SpeedPanel: TPanel;
		bladen: TSpeedButton;
		bspeichern: TSpeedButton;
		bbeenden: TSpeedButton;
		StatusBar: TStatusBar;
		mspeichern: TMenuItem;
    mspeichernunter: TMenuItem;
    N2: TMenuItem;
    mskernprogramm: TMenuItem;
		msBereichsgrenzen: TMenuItem;
    msAktivesAusgabefenster: TMenuItem;
		msMessdaten: TMenuItem;
    msMessdatenexportieren: TMenuItem;
		mModulladen: TMenuItem;
		mlKernprogramm: TMenuItem;
		mlBereichsgrenzen: TMenuItem;
		mlAusgabefenster: TMenuItem;
		mlMessdaten: TMenuItem;
    mlAlteMessdatenaktivieren: TMenuItem;
    mProjektInfostarten: TMenuItem;
		mVideoclipstarten: TMenuItem;
    N3: TMenuItem;
		mVisEditladen1: TMenuItem;
    mexterneskernprg1: TMenuItem;
		mBearbeiten_Editor: TMenuItem;
    mexterneskernprg2: TMenuItem;
    mVisEditladen2: TMenuItem;
    mEinfuegen1: TMenuItem;
    mKopieren1: TMenuItem;
    mRueckgaengig: TMenuItem;
		N6: TMenuItem;
		mAusschneiden1: TMenuItem;
    mLoeschen: TMenuItem;
		mAllesloeschen: TMenuItem;
    msuchen: TMenuItem;
    N7: TMenuItem;
    mSuchennach: TMenuItem;
		mErsetzen: TMenuItem;
		mWeitersuchen: TMenuItem;
		mBearbeiten_RangeVars: TMenuItem;
    mexterneskernprg3: TMenuItem;
		mVisEditladen3: TMenuItem;
    N8: TMenuItem;
    mVariablenlistebereinigen: TMenuItem;
    malleVariablenAutoskalieren: TMenuItem;
    meinzelneVariablenAutoskalieren: TMenuItem;
		mBearbeiten_Ausgaben: TMenuItem;
		mexterneskernprg4: TMenuItem;
		mVisEditladen4: TMenuItem;
    N9: TMenuItem;
    mEinfuegen2: TMenuItem;
    mKopieren2: TMenuItem;
		mAusschneiden2: TMenuItem;
    N10: TMenuItem;
		mNeuzeichnen: TMenuItem;
    mOptionen_Editor: TMenuItem;
    mAutofunktionen: TMenuItem;
    mTextueberpruefung: TMenuItem;
		mOptionen_RangeVars: TMenuItem;
		Datensatzwechseln1: TMenuItem;
    mw1: TMenuItem;
		mw2: TMenuItem;
    mw3: TMenuItem;
		N11: TMenuItem;
    mwDatensatzladen: TMenuItem;
		mwaktuellenDatensatz: TMenuItem;
    N12: TMenuItem;
    maktuellenDatensatzumben: TMenuItem;
    maktuellenDatensatzkopierennach: TMenuItem;
		mk1: TMenuItem;
    mk2: TMenuItem;
		mk3: TMenuItem;
    maktuellenDatensatztauschenmit: TMenuItem;
    mt1: TMenuItem;
    mt2: TMenuItem;
    mt3: TMenuItem;
    mEingaben: TMenuItem;
		mProgrammeditor: TMenuItem;
		mstartwerte: TMenuItem;
    mbereichsgrenzen: TMenuItem;
    mSchieberSchalter: TMenuItem;
    mSchieber: TMenuItem;
    mSchalter: TMenuItem;
    mTaster: TMenuItem;
		mVariablendefinieren: TMenuItem;
		mNeueVariabledefinieren: TMenuItem;
		mSelbstdefinierteVariableloeschen: TMenuItem;
		mAusgaben_Standard: TMenuItem;
    mNeuesAusgabefenster1: TMenuItem;
		mAusgaben_Ausgaben: TMenuItem;
		mNeuesAusgabefenster2: TMenuItem;
		mAusgabefensterOptionen: TMenuItem;
    N13: TMenuItem;
		mBildzwischenspeicher: TMenuItem;
    mHintergrundbildexportieren: TMenuItem;
    N14: TMenuItem;
		mEditieren_gr: TMenuItem;
		N15: TMenuItem;
    mGrossanzeige: TMenuItem;
		mGraphendarstellung: TMenuItem;
    mBalkendarstellung: TMenuItem;
    mZeigerinstrument: TMenuItem;
		mAnimation_Ausgaben: TMenuItem;
    mStempeln: TMenuItem;
    N16: TMenuItem;
    mEditieren: TMenuItem;
    N17: TMenuItem;
    mLinie: TMenuItem;
		mRechteck: TMenuItem;
		mKreis: TMenuItem;
    mVektor: TMenuItem;
		mBreitpfeil: TMenuItem;
    mFeder: TMenuItem;
		mBitmap: TMenuItem;
		mBenutzerdefiniertesBitmap: TMenuItem;
		mUhr: TMenuItem;
    mText: TMenuItem;
		N18: TMenuItem;
		mRechteckkette: TMenuItem;
    mReihenvektor: TMenuItem;
    Linienfarbe1: TMenuItem;
		mlschwarz: TMenuItem;
    mlweiss: TMenuItem;
    mlblau: TMenuItem;
    mlrot: TMenuItem;
    mlgruen: TMenuItem;
    mlgelb: TMenuItem;
    mltuerkis: TMenuItem;
		mlviolett: TMenuItem;
		Fllfarbe1: TMenuItem;
    mfschwarz: TMenuItem;
    mfweiss: TMenuItem;
		mfblau: TMenuItem;
		mfrot: TMenuItem;
		mfgruen: TMenuItem;
		mfgelb: TMenuItem;
    mftuerkis: TMenuItem;
		mfviolett: TMenuItem;
    mVerbinden_Ausgaben: TMenuItem;
    mfixiert: TMenuItem;
		mrelativ: TMenuItem;
    mabsolut: TMenuItem;
		mkonstanteForm: TMenuItem;
		N19: TMenuItem;
		mMasterpunkt: TMenuItem;
		mNachlaeufer: TMenuItem;
    mBezugsGraphBalken: TMenuItem;
		mBeziehungenzeigen: TMenuItem;
    N20: TMenuItem;
		mabsolutenNullpunktwaehlen: TMenuItem;
    mprogLauf: TMenuItem;
		mstart_original: TMenuItem;
    mstart_reproduktion: TMenuItem;
		mstart_modell: TMenuItem;
    N21: TMenuItem;
    mErneutstarten: TMenuItem;
    mAusgabefensterReihenfolgeaendern: TMenuItem;
		mAusgabefensterReihenfolgewiederherstellen: TMenuItem;
		mindex: TMenuItem;
		mHilfeverwenden: TMenuItem;
    N23: TMenuItem;
		mInfoueber: TMenuItem;
    mlAltesKernprogrammaktivieren: TMenuItem;
    mDreieck: TMenuItem;
    N24: TMenuItem;
    Liniendicke1: TMenuItem;
		mftransparent: TMenuItem;
    mdkeine: TMenuItem;
    mdduenn: TMenuItem;
    mdmittel: TMenuItem;
		mddick: TMenuItem;
		mdsehrdick: TMenuItem;
		Linienart1: TMenuItem;
		madash: TMenuItem;
		masolid: TMenuItem;
		madot: TMenuItem;
		madashdot: TMenuItem;
		madashdotdot: TMenuItem;
    N25: TMenuItem;
    mdialogfuergraphikdatenablage: TMenuItem;
    mdateistrich: TMenuItem;
		mdatei1: TMenuItem;
    mdatei2: TMenuItem;
		mdatei3: TMenuItem;
    mdatei4: TMenuItem;
		mdatei5: TMenuItem;
    ladendialog: TOpenDialog;
    speicherndialog: TSaveDialog;
		Timer: TTimer;
		bstart: TSpeedButton;
    bstop: TSpeedButton;
		beinzelschritt: TSpeedButton;
    bpause: TSpeedButton;
    Bevel1: TBevel;
		Bevel2: TBevel;
    boriginal: TSpeedButton;
    breproduktion: TSpeedButton;
    bmodell: TSpeedButton;
		N4: TMenuItem;
		msprachewaehlen: TMenuItem;
    mWiederholen: TMenuItem;
		N5: TMenuItem;
    mallesauswaehlen: TMenuItem;
    mbezugsgraphbalkenxy: TMenuItem;
		mbezugsgraphbalkenx: TMenuItem;
		mbezugsgraphbalkeny: TMenuItem;
    N26: TMenuItem;
		mlanderefarbe: TMenuItem;
    N27: TMenuItem;
		mfanderefarbe: TMenuItem;
		mrelativenNullpunktwaehlen: TMenuItem;
    mNullpunktloeschen: TMenuItem;
    mebenen: TMenuItem;
    N28: TMenuItem;
    lzrw: Tlzrw1;
    mPAKMAEigenschaften: TMenuItem;
    bdrucken: TSpeedButton;
    N22: TMenuItem;
		mdrucken: TMenuItem;
		mdruckereinrichten: TMenuItem;
		druckereinstellendialog: TPrintDialog;
    druckendialog: TPrintDialog;
    mMitKernspeichernunter: TMenuItem;
		bmodus: TSpeedButton;
    Bevel3: TBevel;
    berneutstarten: TSpeedButton;
		Bevel4: TBevel;
		mmodus: TMenuItem;
    mdatei_runtime: TMenuItem;
		mDatei5_runtime: TMenuItem;
    mDatei4_runtime: TMenuItem;
		mDatei3_runtime: TMenuItem;
    mDatei2_runtime: TMenuItem;
		mDatei1_runtime: TMenuItem;
		N29: TMenuItem;
    mBeenden_runtime: TMenuItem;
    N30: TMenuItem;
		mPAKMAEinstellungen_runtime: TMenuItem;
		mSprachewaehlen_runtime: TMenuItem;
    N31: TMenuItem;
    mmodus_runtime: TMenuItem;
    mVideoclipstarten_runtime: TMenuItem;
		mProjektInfostarten_runtime: TMenuItem;
    N32: TMenuItem;
    mDruckereinrichten_runtime: TMenuItem;
    mDrucken_runtime: TMenuItem;
    N34: TMenuItem;
    moeffnen_runtime: TMenuItem;
		mBearbeiten_standard_runtime: TMenuItem;
		mVisEditladen1_runtime: TMenuItem;
    mBearbeiten_ausgaben_runtime: TMenuItem;
    mVisEditladen2_runtime: TMenuItem;
    mNeuzeichnen_runtime: TMenuItem;
		mEingaben_runtime: TMenuItem;
		mBereichsgrenzen_runtime: TMenuItem;
		mStartwerte_runtime: TMenuItem;
    mProgrammeditor_runtime: TMenuItem;
		mAusgaben_ausgaben_runtime: TMenuItem;
    mBildzwischenspeicher_runtime: TMenuItem;
    mstempeln_runtime: TMenuItem;
    bildspeicherndialog: TSavePictureDialog;
		mScreenshotspeichern_runtime: TMenuItem;
		mScreenshotspeichern: TMenuItem;
		N33: TMenuItem;
		mSerielleGeraetedefinieren: TMenuItem;
    N35: TMenuItem;
    manimationselementeuebersicht: TMenuItem;
		N36: TMenuItem;
    mausgabeelementeuebersicht: TMenuItem;
		lfaktor: TLabel;
    N37: TMenuItem;
		mgraphendatenimmerzeichnen: TMenuItem;
		mGraphendatenimmerzeichnen_runtime: TMenuItem;
    bausschneiden: TSpeedButton;
		bkopieren: TSpeedButton;
    beinfuegen: TSpeedButton;
    bscreenshot: TSpeedButton;
		Bevelausschneiden: TBevel;
		lgeschwindigkeit: TLabel;
		bviseditladen: TSpeedButton;
		Bevel5: TBevel;
		blinktimer: TTimer;
		mtoolleiste: TMenuItem;
		mEbenenFenster: TMenuItem;
    N38: TMenuItem;
		mGitteranzeigen: TMenuItem;
		mGitterEigenschaften: TMenuItem;
    sgeschwindigkeit: TTrackBar;
    bgitteranzeigen: TSpeedButton;
		bAndereFenster: TSpeedButton;
    pmAndereFenster: TPopupMenu;
    bEbenenGruppen: TSpeedButton;
    pmEbenenGruppen: TPopupMenu;
    msSerielleMessdaten: TMenuItem;
		msSerielleMessdatenExportieren: TMenuItem;
    mlSerielleMessdaten: TMenuItem;
    mlAlteserielleMessdatenaktivieren: TMenuItem;
    bEbenenGruppeHoch: TSpeedButton;
    bEbenenGruppeRunter: TSpeedButton;
		Bevel6: TBevel;
    mSkala: TMenuItem;
    StopTimer: TTimer;
    mSelbstdefinierteVariableeditieren: TMenuItem;
		bAusgabefensterNachher: TSpeedButton;
    bAusgabefensterVorher: TSpeedButton;
		Bevel7: TBevel;
		mKernprogrammErweiterung: TMenuItem;
    mKernprogrammErweiterung_Runtime: TMenuItem;
    mGraphendatenimmeraktualisieren: TMenuItem;
    mProjektBemerkungeneditieren: TMenuItem;
    mProjektBemerkungenansehen_runtime: TMenuItem;
		mLoeschen_Ausgaben: TMenuItem;
		mVideo: TMenuItem;
    N39: TMenuItem;
    N40: TMenuItem;
    mCASSYSEinstellungen: TMenuItem;
    mBeziehungenzeigen2: TMenuItem;
		procedure FormCreate(Sender: TObject);
		procedure mueberlappendClick(Sender: TObject);
    procedure UpdateMenuItems(Sender: TObject);
		procedure mnebeneinanderClick(Sender: TObject);
		procedure mbeendenClick(Sender: TObject);
		procedure FormDestroy(Sender: TObject);
    procedure mProgrammeditorClick(Sender: TObject);
		procedure mNeuesAusgabefenster1Click(Sender: TObject);
    procedure bladenClick(Sender: TObject);
		procedure mBildzwischenspeicherClick(Sender: TObject);
    procedure moeffnenClick(Sender: TObject);
		procedure mLinieClick(Sender: TObject);
    procedure mRechteckClick(Sender: TObject);
    procedure mDreieckClick(Sender: TObject);
    procedure mKreisClick(Sender: TObject);
    procedure mVektorClick(Sender: TObject);
		procedure mBreitpfeilClick(Sender: TObject);
		procedure mFederClick(Sender: TObject);
    procedure mBitmapClick(Sender: TObject);
		procedure mBenutzerdefiniertesBitmapClick(Sender: TObject);
    procedure mUhrClick(Sender: TObject);
		procedure mTextClick(Sender: TObject);
    procedure mRechteckketteClick(Sender: TObject);
    procedure mReihenvektorClick(Sender: TObject);
		procedure mbereichsgrenzenClick(Sender: TObject);
		procedure mstartwerteClick(Sender: TObject);
		procedure FormActivate(Sender: TObject);
		procedure FormCloseQuery(Sender: TObject; var CanClose: Boolean);
		procedure mneuClick(Sender: TObject);
    procedure FormClose(Sender: TObject; var Action: TCloseAction);
		procedure mdatei1Click(Sender: TObject);
		procedure mdatei2Click(Sender: TObject);
		procedure mdatei3Click(Sender: TObject);
    procedure mdatei4Click(Sender: TObject);
    procedure mdatei5Click(Sender: TObject);
		procedure mSchieberClick(Sender: TObject);
    procedure mSchalterClick(Sender: TObject);
		procedure mTasterClick(Sender: TObject);
    procedure mBalkendarstellungClick(Sender: TObject);
		procedure mZeigerinstrumentClick(Sender: TObject);
		procedure mGraphendarstellungClick(Sender: TObject);
    procedure mGrossanzeigeClick(Sender: TObject);
    procedure mspeichernClick(Sender: TObject);
		procedure mspeichernunterClick(Sender: TObject);
    procedure mstart_modellClick(Sender: TObject);
    procedure mstart_reproduktionClick(Sender: TObject);
		procedure TimerTimer(Sender: TObject);
		procedure mstart_originalClick(Sender: TObject);
    procedure mErneutstartenClick(Sender: TObject);
		procedure bstartClick(Sender: TObject);
    procedure beinzelschrittClick(Sender: TObject);
    procedure bstopClick(Sender: TObject);
		procedure bpauseClick(Sender: TObject);
    procedure sgeschwindigkeitChange(Sender: TObject);
		procedure mNeueVariabledefinierenClick(Sender: TObject);
		procedure mSelbstdefinierteVariableloeschenClick(Sender: TObject);
		procedure mAusgabefensterOptionenClick(Sender: TObject);
		procedure mHintergrundbildexportierenClick(Sender: TObject);
    procedure mStempelnClick(Sender: TObject);
		procedure mdialogfuergraphikdatenablageClick(Sender: TObject);
		procedure bspeichernClick(Sender: TObject);
		procedure mEditierenClick(Sender: TObject);
		procedure mEditieren_grClick(Sender: TObject);
		procedure mlschwarzClick(Sender: TObject);
		procedure mlweissClick(Sender: TObject);
    procedure mlblauClick(Sender: TObject);
    procedure mlrotClick(Sender: TObject);
		procedure mlgruenClick(Sender: TObject);
		procedure mlgelbClick(Sender: TObject);
    procedure mltuerkisClick(Sender: TObject);
    procedure mlviolettClick(Sender: TObject);
    procedure mdkeineClick(Sender: TObject);
    procedure mdduennClick(Sender: TObject);
		procedure mdmittelClick(Sender: TObject);
    procedure mddickClick(Sender: TObject);
    procedure mdsehrdickClick(Sender: TObject);
		procedure masolidClick(Sender: TObject);
    procedure madashClick(Sender: TObject);
    procedure madotClick(Sender: TObject);
    procedure madashdotClick(Sender: TObject);
		procedure madashdotdotClick(Sender: TObject);
		procedure mftransparentClick(Sender: TObject);
		procedure mfschwarzClick(Sender: TObject);
		procedure mfweissClick(Sender: TObject);
		procedure mfblauClick(Sender: TObject);
    procedure mfrotClick(Sender: TObject);
    procedure mfgruenClick(Sender: TObject);
		procedure mfgelbClick(Sender: TObject);
		procedure mftuerkisClick(Sender: TObject);
		procedure mfviolettClick(Sender: TObject);
		procedure mrelativClick(Sender: TObject);
		procedure mfixiertClick(Sender: TObject);
    procedure mkonstanteFormClick(Sender: TObject);
    procedure mMasterpunktClick(Sender: TObject);
    procedure mNachlaeuferClick(Sender: TObject);
		procedure mBeziehungenzeigenClick(Sender: TObject);
		procedure mabsolutenNullpunktwaehlenClick(Sender: TObject);
		procedure mNeuzeichnenClick(Sender: TObject);
		procedure mAusschneiden2Click(Sender: TObject);
    procedure mKopieren2Click(Sender: TObject);
		procedure mEinfuegen2Click(Sender: TObject);
    procedure mLoeschenClick(Sender: TObject);
    procedure mabsolutClick(Sender: TObject);
    procedure mw1Click(Sender: TObject);
    procedure mw2Click(Sender: TObject);
    procedure mw3Click(Sender: TObject);
		procedure mk1Click(Sender: TObject);
		procedure mk2Click(Sender: TObject);
    procedure mk3Click(Sender: TObject);
    procedure mt1Click(Sender: TObject);
		procedure mt2Click(Sender: TObject);
		procedure mt3Click(Sender: TObject);
		procedure maktuellenDatensatzumbenClick(Sender: TObject);
    procedure mwDatensatzladenClick(Sender: TObject);
    procedure mwaktuellenDatensatzClick(Sender: TObject);
		procedure mVariablenlistebereinigenClick(Sender: TObject);
		procedure malleVariablenAutoskalierenClick(Sender: TObject);
    procedure meinzelneVariablenAutoskalierenClick(Sender: TObject);
    procedure mProjektInfostartenClick(Sender: TObject);
		procedure mVideoclipstartenClick(Sender: TObject);
    procedure mVisEditladen1Click(Sender: TObject);
		procedure mVisEditladen2Click(Sender: TObject);
    procedure mVisEditladen3Click(Sender: TObject);
		procedure mVisEditladen4Click(Sender: TObject);
    procedure mexterneskernprg1Click(Sender: TObject);
		procedure mexterneskernprg2Click(Sender: TObject);
    procedure mexterneskernprg3Click(Sender: TObject);
    procedure mexterneskernprg4Click(Sender: TObject);
    procedure mAusgabefensterReihenfolgeaendernClick(Sender: TObject);
    procedure mAusgabefensterReihenfolgewiederherstellenClick(Sender: TObject);
    procedure mInfoueberClick(Sender: TObject);
    procedure mHilfeverwendenClick(Sender: TObject);
		procedure mindexClick(Sender: TObject);
		procedure mAusschneiden1Click(Sender: TObject);
    procedure mKopieren1Click(Sender: TObject);
    procedure mEinfuegen1Click(Sender: TObject);
		procedure mAllesloeschenClick(Sender: TObject);
		procedure mskernprogrammClick(Sender: TObject);
		procedure mlKernprogrammClick(Sender: TObject);
		procedure msBereichsgrenzenClick(Sender: TObject);
		procedure mlBereichsgrenzenClick(Sender: TObject);
    procedure msAktivesAusgabefensterClick(Sender: TObject);
    procedure mlAusgabefensterClick(Sender: TObject);
		procedure msMessdatenClick(Sender: TObject);
		procedure mlMessdatenClick(Sender: TObject);
		procedure msMessdatenexportierenClick(Sender: TObject);
    procedure mlAlteMessdatenaktivierenClick(Sender: TObject);
		procedure mlAltesKernprogrammaktivierenClick(Sender: TObject);
    procedure msprachewaehlenClick(Sender: TObject);
    procedure mSuchennachClick(Sender: TObject);
		procedure mErsetzenClick(Sender: TObject);
		procedure mWeitersuchenClick(Sender: TObject);
    procedure mallesauswaehlenClick(Sender: TObject);
    procedure mbezugsgraphbalkenxyClick(Sender: TObject);
    procedure mbezugsgraphbalkenxClick(Sender: TObject);
    procedure mbezugsgraphbalkenyClick(Sender: TObject);
    procedure mlanderefarbeClick(Sender: TObject);
		procedure mfanderefarbeClick(Sender: TObject);
    procedure mrelativenNullpunktwaehlenClick(Sender: TObject);
    procedure mNullpunktloeschenClick(Sender: TObject);
		procedure FormResize(Sender: TObject);
    procedure mPAKMAEigenschaftenClick(Sender: TObject);
    procedure mdruckenClick(Sender: TObject);
		procedure mdruckereinrichtenClick(Sender: TObject);
    procedure bdruckenClick(Sender: TObject);
    procedure mMitKernspeichernunterClick(Sender: TObject);
		procedure mmodusClick(Sender: TObject);
		procedure FormKeyDown(Sender: TObject; var Key: Word;
			Shift: TShiftState);
		procedure mScreenshotspeichernClick(Sender: TObject);
    procedure mSerielleGeraetedefinierenClick(Sender: TObject);
		procedure StatusBarDrawPanel(StatusBar: TStatusBar;
			Panel: TStatusPanel; const Rect: TRect);
    procedure StatusBarResize(Sender: TObject);
    procedure mAutofunktionenClick(Sender: TObject);
		procedure mTextueberpruefungClick(Sender: TObject);
		procedure FormKeyPress(Sender: TObject; var Key: Char);
		procedure manimationselementeuebersichtClick(Sender: TObject);
		procedure bmodellClick(Sender: TObject);
		procedure breproduktionClick(Sender: TObject);
		procedure boriginalClick(Sender: TObject);
		procedure mRueckgaengigClick(Sender: TObject);
		procedure mgraphendatenimmerzeichnenClick(Sender: TObject);
		procedure bausschneidenClick(Sender: TObject);
		procedure bkopierenClick(Sender: TObject);
		procedure beinfuegenClick(Sender: TObject);
		procedure blinktimerTimer(Sender: TObject);
		procedure mtoolleisteClick(Sender: TObject);
		procedure mEbenenFensterClick(Sender: TObject);
		procedure mebenengruppenClick(Sender: TObject);
		procedure mGitterEigenschaftenClick(Sender: TObject);
		procedure mGitteranzeigenClick(Sender: TObject);
		procedure bgitteranzeigenClick(Sender: TObject);
		procedure bAndereFensterClick(Sender: TObject);
		procedure pmAndereFensterPopup(Sender: TObject);
		procedure bEbenenGruppenClick(Sender: TObject);
		procedure pmEbenenGruppenPopup(Sender: TObject);
		procedure msSerielleMessdatenClick(Sender: TObject);
		procedure msSerielleMessdatenExportierenClick(Sender: TObject);
		procedure mlSerielleMessdatenClick(Sender: TObject);
		procedure mlAlteserielleMessdatenaktivierenClick(Sender: TObject);
		procedure bEbenenGruppeHochClick(Sender: TObject);
		procedure bEbenenGruppeRunterClick(Sender: TObject);
		procedure sgeschwindigkeitKeyDown(Sender: TObject; var Key: Word;
			Shift: TShiftState);
		procedure mSkalaClick(Sender: TObject);
    procedure StopTimerTimer(Sender: TObject);
    procedure mSelbstdefinierteVariableeditierenClick(Sender: TObject);
		procedure bAusgabefensterVorherClick(Sender: TObject);
		procedure bAusgabefensterNachherClick(Sender: TObject);
    procedure mKernprogrammErweiterungClick(Sender: TObject);
		procedure mGraphendatenimmeraktualisierenClick(Sender: TObject);
    procedure mProjektBemerkungeneditierenClick(Sender: TObject);
    procedure mLoeschen_AusgabenClick(Sender: TObject);
		procedure mVideoClick(Sender: TObject);
    procedure mCASSYSEinstellungenClick(Sender: TObject);
    procedure FormKeyUp(Sender: TObject; var Key: Word;
      Shift: TShiftState);
	private
    { Private declarations }
    procedure CreateMDIChild(const Name: shortstring);
    procedure ShowHint(Sender: TObject);
  public
		compiler_nicht_gefunden: Boolean;
    hvisedit: thandle;
		topausgabe, alttopausgabe: Longint;
		ausgaben: pcollectionx;
		global_zwischenspeichern: Boolean;{&SB1: neu}

		{ Kollektion f¸r Ausgabefenster : }
    {Zwischenablageformat zur ‹bernahme der Kernprogramm-Daten:}
		cf_pakma: Word;

		{Geschwindigkeit der Reproduktion:}
		speed: Real48;
		{Art des Kernprogramm-Ablaufs:}
		Ablauf: shortstring;



    {Variablen f¸r Statuszeile:}
		BmpStatusBar: HBitmap;
		BmpStatusLine: HBitmap;
    CurrentID: Word;
    CurrentPopup: HMenu;

    {Statusvariablen f¸r versch. Fenster:}

		{File zum Speichern der Messwerte:}
    wertedatei: file;
    anz_aus: Integer;{Anzahl der Variablen im Ausgabe-Befehl}


		{Hilfe-System:}
    Help: Boolean;

		{Filename f¸r aktuelles Projekt:}
		ProjektFileName,
		ProjektFullFileName: array[0..255] of Char;

		param_geladen: Boolean;{&SB20: neu}

		zu_ladendes_projekt: shortstring;{&SB51: neu}

		letzte_dateien: array[1..max_letzte_dateien] of shortstring;{&SB61: neu}
		letzte_dateien_anzahl: Byte;

		lade_dir: shortstring;{&SB91: neu}

		bereichsgrenzen: tbereichsgrenzen;
		varwindow: tvarwindow;
		ewindow: tewindow;
		exwindow: TeXwindow;
		html_aufruf, von_cd, entwicklungsmodus: Boolean;
		aktuelles_menue: Byte;
		projektoptionen: record
			kern_compiliert: Byte;
			visedit: Boolean;
			was_zuerst_laden: twas_zuerst_laden;
		end;
		elementnamen_farbe, marken_farbe: tcolor;
		editor_befehle, editor_normale_befehle, editor_mess_befehle, editor_variablen: Boolean;
		editor_cursorpos, editorX_cursorpos_Init, editorX_cursorpos_Ausgabe: Longint;
		ablage: pcollectionx;
		gerade_geladen: Boolean;
		ablaufbutton_warten: Boolean;
		sperre_eingaben: (sekeine, seabsnullpunkt, serelnullpunkt, senachlaeufer, seabbruch, seSkalaReferenz);
		gitteranzeigen: Boolean;
		gitterfarbe: tcolor;
		gitterposition: tgitterposition;
		gitterursprungx, gitterursprungy, gitterweite: Integer;
		AusschneidenFenster: TGEdit;
		VerschiebenListe: PCollectionX;
		ProjektLauf, WarteAufBMPDialog: Boolean;
		AblaufCounter: Integer;

		procedure closechildren;
		function anzahl_ausgaben: Integer;
		procedure prepare_ramdisk;
		procedure Clear_RamDisk;
		procedure SaveFiles;
    procedure StartAufruf(var msg: tmessage);
    function check_restart(modus: Byte; var graph_zuruecksetzen: Boolean): Boolean;{&SB13: neu}
		procedure Cancel_kern(var Msg: TMessage); message cm_cancelkern;
    procedure startmeldung(var Msg: TMessage); message wm_pakma_startmess;
    procedure endmeldung(var Msg: TMessage); message wm_pakma_endmess;
		procedure Check_Schiebernamen;{&CK33a:neue Prozedur}
    function Check_Schieber: Boolean;{&CK34a:neue Prozedur}
    function Kern_Freigabe: Boolean;{&CK23a}
		procedure WerteLesen;
		procedure GetMessung(var Msg: TMessage); message wm_pakma_getdata;
    procedure GetNeugraf(var Msg: TMessage); message wm_pakma_neugraf;
    procedure GetCleargraf(var Msg: TMessage); message wm_pakma_cleargraf;
    procedure ReadSchieber(var Msg: TMessage); message wm_pakma_rschieber;
		procedure Clear_errorfile;
		function read_errorfile: Boolean;
		procedure clear_valuefile;
(*						 PROCEDURE EditorSpeichern(var Msg : TMessage); virtual cm_first + cm_SaveEditor;
						 PROCEDURE EditorLaden(var Msg : TMessage); virtual cm_first + cm_LoadEditor;
						 PROCEDURE RangeSpeichern(var Msg : TMessage); virtual cm_first + cm_SaveRange;
						 PROCEDURE RangeLaden(var Msg : TMessage); virtual cm_first + cm_LoadRange;
						 PROCEDURE AusgabeSpeichern(var Msg : TMessage); virtual cm_first+cm_SaveActiveOut;
						 PROCEDURE AusgabeLaden(var Msg : TMessage); virtual cm_first + cm_LoadOut;*)
    function KonfSichern: Boolean;
    function Konfspeichern(mit_kern: Boolean): Boolean;
(*						 PROCEDURE load_data(VAR Msg: TMessage); virtual cm_first + cm_load_data;
						 PROCEDURE save_data(VAR Msg: TMessage); virtual cm_first + cm_save_data;
						 PROCEDURE save_data_sid(VAR Msg: TMessage); virtual cm_first + cm_save_sid;  {&CK50a}
						 PROCEDURE Write_mit_Info_starten(var Msg : TMessage);virtual cm_first + cm_Info_start; {&SB45: ge‰ndert}
						 PROCEDURE Videoclip_starten(var Msg : TMessage);virtual cm_first + cm_Video_start; {&SB45: ge‰ndert}*)
		procedure BeendeHilfe;
    procedure Reduziere_Fenster(var Msg: TMessage); message cm_reduziere_fenster;{&CK13:neu}
    procedure zwischenspeichern_umschalten;{&SB1: neu}
		procedure set_TGedit_paint(nicht_paint: Boolean);{&SB1: neu}
		procedure externes_kernprogramm;
    (*             procedure alte_messdaten(msg:tmessage); virtual cm_first + id_alte_messdaten; {&SB34: neu}*)
    procedure letzte_datei_laden(nr: Byte);
		procedure visedit_laden;
    procedure externe_variablen;{&SB75: neu}
		(*             procedure altes_kernprogramm(msg:tmessage); virtual cm_first + id_altes_kernprogramm; {&SB76: neu}*)
		procedure visedit_aktiv(var msg: tmessage); message wm_visedit2pakma;
		procedure pakma_bestaetigung(var msg: tmessage); message wm_pakma2pakma;
		procedure autoimport_kern_vars(var msg: tmessage); message wm_autoimport_kern_vars;{&SB77: neu}
		function getausgabennr(nhandle: thandle): Longint;
		procedure taste_in_kern(var msg: tmessage); message wm_pakma_taste;
		function getNewElementName(element: pelement): String;
		procedure fenster_bewegt(var msg: tmessage); message wm_move;
		procedure stempeln_message(var msg: tmessage); message wm_pakma_stempeln;
		procedure goto_runtimemodus;
		procedure goto_entwicklungsmodus;
		procedure kern_getcomvalue(var msg: tmessage); message wm_pakma_getcomvalue;
		procedure kern_initcomdevice(var msg: tmessage); message wm_pakma_initcomdevice;
		procedure erstelle_kern_elementindex;
		procedure kern_setzelinienfarbe(var msg: tmessage); message wm_pakma_setzelinienfarbe;
		procedure kern_setzefuellfarbe(var msg: tmessage); message wm_pakma_setzefuellfarbe;
		procedure CallGetMessung_cleargraf(scr: hdc; p: tgedit; teil: pgrafenfenster);
		procedure kern_cleargraf_einen(var msg: tmessage); message wm_pakma_cleargraf_einen;
		procedure minimieren(var msg: tmessage); message wm_syscommand;
		procedure kern_vorb_seriell(var msg: tmessage); message wm_kern_vorb_seriell;
		procedure ablaufbutton_blinken(var msg: tmessage); message wm_pakma_ablaufbutton_blinken;
		procedure kern_getimportvalue(var msg: tmessage); message wm_pakma_getimportvalue;
		procedure kern_vorb_import(var msg: tmessage); message wm_kern_vorb_import;
		procedure kern_neue_zeile_import(var msg: tmessage); message wm_kern_neue_zeile_import;
		procedure enable_startschieber(state: Boolean);
		procedure kern_element_sichtbar(var msg: tmessage); message wm_pakma_element_sichtbar;
		procedure SetzeTitel;
		procedure ResetGitter;
		procedure pmAndereFensterClick(Sender: TObject);
		procedure pmEbenenGruppenClick(Sender: TObject);
		procedure kern_autoskalieren(var msg: tmessage); message wm_pakma_autoskalieren;
		procedure Kern_MausSichtbar(var Msg: tmessage); message wm_pakma_maussichtbar;
		procedure ShowBMPDialog;
		procedure Kern_VideoIntervall(var Msg: tmessage); message wm_pakma_VideoIntervall;
		procedure Kern_VideoFrame(var Msg: tmessage); message wm_pakma_SetzeVideoFrame;
		procedure kern_InitSeriellMaus(var msg: tmessage); message wm_pakma_InitSeriellMaus;
		procedure kern_Vorb_SeriellMaus(var msg: tmessage); message wm_kern_Vorb_SeriellMaus;
		procedure kern_GetSeriellMausValue(var msg: tmessage); message wm_pakma_GetSeriellMausValue;
		procedure kern_SetSeriellMausInterval(var msg: tmessage); message wm_pakma_SetSeriellMausInterval;
		procedure kern_InitCassy(var msg: tmessage); message wm_pakma_InitCassy;
		procedure kern_Vorb_Cassy(var msg: tmessage); message wm_kern_Vorb_Cassy;
		procedure kern_SetCassyInterval(var msg: tmessage); message wm_pakma_SetCassyInterval;
		procedure kern_SetCassyValue(var msg: tmessage); message wm_pakma_SetCassyValue;
		procedure kern_GetCassyValue(var msg: tmessage); message wm_pakma_GetCassyValue;
		procedure kern_Cassy_m_bereich(var msg: tmessage); message wm_pakma_Cassy_m_bereich;
		procedure kern_Cassy_Repro(var msg: tmessage); message wm_pakma_SetReproCassy;
		procedure kern_Cassy_Anzahl_Messungen(var msg: tmessage); message wm_pakma_SetAnzahlMessungenCassy;
		procedure kern_Cassy_Trigger(var msg: tmessage); message wm_pakma_SetTriggerCassy;
	end;

var
	pakmaform: Tpakmaform;
	bitmap_zaehler, rv_zaehler: Word;{&SB8,19: neu}
	datei_version: Real48;{&SB7: neu}
	compiliert: Byte;{&SB13: neu}
	letzter_aufruf: tdatetime;{&SB18: neu}
	was_erneut_starten: Byte;{&SB32: neu}
	projekt_laedt_gerade: Boolean;{&SB47: neu}
	projektstart_abfrage: Boolean;{&SB64: neu}
	unterdruecke_startbildschirm: Boolean;{&SB69: neu}
	compiler_vorhanden, netz, visedit_vorhanden: Boolean;{&SB82: neu}

	altdraw1, altdraw2, altdraw3, altdraw4: Boolean;{&SB87: neu}

	zeige_dialog_graphdaten, auto_farbtiefe: Boolean;{&SB129: neu}

	abs_nullpunkt_bmp, rel_nullpunkt_bmp, masterpunkt_bmp, runtime_bmp, visedit_bmp,
	was_zuerst_laden_bmp, haekchen_bmp, funktionspfeil_bmp, abs_nullpunkt_bewegen_bmp: tbitmap;
	instanznr, old_bitsperpixel, bitsperpixel, old_vrefresh: Longint;
	betriebssystem: TOSVersionInfo;
	Force_Update_Chart: Boolean;
	PAKMAName: String;
	StartEvent: THandle;

(*  pakmess_dllhandle:thandle;
	procaddress:pointer;
	long1,long2,long_return:longint;
	real1,real2,real_return:real48;
	string1:shortstring='Hello World';
	string1_ptr16,string1_ptr:pshortstring;
	word_return:word;
	pointer_return:pointer;*)

implementation

uses frange, relem, fstrtbmp, pakobj, fstart, fdebug, fstempel,
	finfo, shellapi, ffarbe, fpakeig, fspeichern, foeffnen, paksave,
	fautofun, anielemuebersicht, fneueelemente, feigengraph, febenen,
	febenengruppen, feigengitter, fProjektBem, pakkern, pakmessx,
  fCassyEinstellungen;

{uses paksave;}

var
	Lock_Startaufruf: Boolean;{&CK14}

	{$R *.DFM}

constructor TEbene.Init(Name: string);
begin
	Daten.Name := Name;
	Daten.Sichtbar := True;
end;

constructor TEbene.Init(EbenenDaten: REbene);
begin
	Daten := EbenenDaten;
end;

constructor TEbenenGruppe.Init(Name: string);
begin
	Daten.Name := Name;
end;

constructor TEbenenGruppe.Init(EbenenGruppenDaten: REbenenGruppe);
begin
	Daten := EbenenGruppenDaten;
end;

procedure Tpakmaform.FormCreate(Sender: TObject);
var
	letzte_datei_string: shortstring;
	pz, pz2: Byte;
	(*    task:PTaskentry;*)
	i: Integer;
	hh, tt, H_visedit: Thandle;
	temp, shortpd, shorttd: array[0..255] of Char;
begin
	runtime_bmp := tbitmap.Create;
	runtime_bmp.loadfromresourcename(hinstance, 'runtime');
	visedit_bmp := tbitmap.Create;
	visedit_bmp.loadfromresourcename(hinstance, 'visedit');
	was_zuerst_laden_bmp := tbitmap.Create;
	was_zuerst_laden_bmp.loadfromresourcename(hinstance, 'was_zuerst_laden');
	CheckCassyDLL;
	lade_dir := pd;{&SB91: neu}
	Left := -2000;
	Top := -2000;
	Constraints.MinWidth := bScreenshot.Left + 61 + Width - ClientWidth - 8;
	ClientWidth := 630;
	ClientHeight := 356;

	betriebssystem.dwOSVersionInfoSize := sizeof(tosversioninfo);
	getversionex(betriebssystem);
	if instanznr = -1 then instanznr := handle;
	if not netz then writeinistring('PAKMA.ini', 'PakmaDir', strpas(shortpd));

	{  application.HelpFile:=pd+'\pakhlp.hlp';}
	//	if not netz then writeinistring('PAKMA.ini','Pakma aktiv','Ja');
	entwicklungsmodus := True;
	ewindow := NIL;
	exwindow := NIL;
	bereichsgrenzen := NIL;
	varwindow := NIL;
	repro := False;
	unterdruecke_startbildschirm := False;
	for pz := 1 to paramcount do if gross(ParamStr(pz)) = '/REPRO' then repro := True;

	topausgabe := -1;
	alttopausgabe := -1;
	ausgaben := new(pcollectionx, init);
	Application.OnHint := ShowHint;
	Screen.OnActiveFormChange := UpdateMenuItems;
	aendere_hauptmenue(id_menue_standard);

	global_zwischenspeichern := True;

	new(varliste);{&SB126: neu}

	if not netz then {&SB82: ge‰ndert}
		writeinistring('PAKMA.ini', 'Zu ladendes Projekt', 'N/A');

	projekt_laedt_gerade := False;{&SB47: neu}

	fenster_reihenfolge_aendern := -1;{&SB44: neu}

	laedt_gerade := True;{&SB38: neu}

	data_store := 0;
	draw[1] := False;
	draw[2] := False;
	draw[3] := False;
	draw[4] := False;

	{%PK 22 neu:}
	Altes_Pakma_Format := False;

  bitmap_zaehler := 0;{&SB19: neu}
  rv_zaehler := 0;

  global_zwischenspeichern := True;{&SB1: neu}

	param_geladen := False;{&SB20: neu}

  StrPCopy(ProjektFullFileName, '');

  sendmessage(hwnd_broadcast, wm_terminatekern, 0,0);

	Help := False;{Keine Hilfe gew‰hlt}
  glob_changed := False;
  speed := 1;
  cf_pakma := registerclipboardformat('cf_pakma');

  letzte_dateien_anzahl := 0;{&SB61: neu}

	for pz := 1 to max_letzte_dateien do
  begin
    letzte_datei_string := GetiniString('PAKMA.ini', 'Letzte Datei' + stri(pz), 'N/A');
		if not netz then writeinistring('PAKMA.ini', 'Letzte Datei' + stri(pz), letzte_datei_string);
    letzte_dateien[pz] := letzte_datei_string;
    if letzte_dateien[pz] <> 'N/A' then inc(letzte_dateien_anzahl);
  end;

  if letzte_dateien_anzahl <> 0 then
	begin
    mdateistrich.Visible := True;
    for pz := 1 to letzte_dateien_anzahl do
    begin
      case pz of
				1:
				begin
					mdatei1.Caption := '&1 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
          mdatei1.Visible := True;
          mdatei1_runtime.Caption := '&1 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
          mdatei1_runtime.Visible := True;
        end;
				2:
        begin
          mdatei2.Caption := '&2 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
					mdatei2.Visible := True;
					mdatei2_runtime.Caption := '&2 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
          mdatei2_runtime.Visible := True;
        end;
				3:
        begin
          mdatei3.Caption := '&3 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
          mdatei3.Visible := True;
          mdatei3_runtime.Caption := '&3 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
          mdatei3_runtime.Visible := True;
        end;
        4:
				begin
					mdatei4.Caption := '&4 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
          mdatei4.Visible := True;
          mdatei4_runtime.Caption := '&4 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
					mdatei4_runtime.Visible := True;
        end;
        5:
				begin
          mdatei5.Caption := '&5 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
          mdatei5.Visible := True;
          mdatei5_runtime.Caption := '&5 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
					mdatei5_runtime.Visible := True;
        end;
			end;
    end;
  end;

	temp_verzeichnis_leeren(False);{&SB28: neu}

  prepare_ramdisk;
  clear_ramdisk;
  clear_errorfile;
	strcopy(ProjektFullFilename, '');
  strcopy(ProjektFilename, '');

  compiliert := id_nicht_compiliert;{&SB13: neu}

  was_erneut_starten := id_nicht_compiliert;{&SB32: neu}

	projektstart_abfrage := True;{&SB65: neu}

	hkern := 0;
	hvisedit := 0;

	mSpeichern.Enabled := not cEvaluation;
	mSpeichernUnter.Enabled := not cEvaluation;
	bSpeichern.Enabled := not cEvaluation;
	mskernprogramm.Enabled := not cEvaluation;
	msbereichsgrenzen.Enabled := not cEvaluation;
	msAktivesAusgabefenster.Enabled := not cEvaluation;

	mviseditladen1.Enabled := False;
	mviseditladen2.Enabled := False;
	mviseditladen3.Enabled := False;
	mviseditladen4.Enabled := False;
	mexterneskernprg1.Enabled := False;
	mexterneskernprg2.Enabled := False;
	mexterneskernprg3.Enabled := False;
	mexterneskernprg4.Enabled := False;

	{  sendmessage(hwnd_broadcast,wm_pakma2visedit,handle,0);}

	if fileexists(pd + '\visedit.exe') then
	begin
		visedit_vorhanden := True;
		mviseditladen1.Enabled := True;
		mviseditladen2.Enabled := True;
		mviseditladen3.Enabled := True;
		mviseditladen4.Enabled := True;
		mexterneskernprg1.Enabled := True;
		mexterneskernprg2.Enabled := True;
		mexterneskernprg3.Enabled := True;
    mexterneskernprg4.Enabled := True;
  end
  else visedit_vorhanden := False;

  html_aufruf := False;
  html_aufruf := getinistring('PAKMA.INI', 'Position_Oben_Rechts', '0') = '1';

	zeige_dialog_graphdaten := False;{&SB129: neu}
  timer.interval := wartezeit;

	screen.cursors[cur_linie] := loadcursor(hinstance, 'Linie2');
  screen.cursors[cur_rechteck] := loadcursor(hinstance, 'Rechteck2');
	screen.cursors[cur_vektor] := loadcursor(hinstance, 'Vektor2');
  screen.cursors[cur_pfeil] := loadcursor(hinstance, 'Pfeil2');
  screen.cursors[cur_text] := loadcursor(hinstance, 'text2');
  screen.cursors[cur_uhr] := loadcursor(hinstance, 'uhr2');
  screen.cursors[cur_bitmap] := loadcursor(hinstance, 'bitmap2');
  screen.cursors[cur_kreis] := loadcursor(hinstance, 'kreis2');
	screen.cursors[cur_feder] := loadcursor(hinstance, 'feder2');
	screen.cursors[cur_skala] := loadcursor(hinstance, 'skala2');
	screen.cursors[cur_video] := loadcursor(hinstance, 'video2');
	screen.cursors[cur_widerstandkette] := loadcursor(hinstance, 'widerstandkette2');
	screen.cursors[cur_vektor_reihe] := loadcursor(hinstance, 'vektor_reihe2');
	screen.cursors[cur_benutzer_bitmap] := loadcursor(hinstance, 'benutzer_bitmap2');
	screen.cursors[cur_dreieck] := loadcursor(hinstance, 'dreieck2');
	screen.cursors[cur_abs_nullpunkt] := loadcursor(hinstance, 'abs_null2');
	screen.cursors[cur_rel_nullpunkt] := loadcursor(hinstance, 'rel_null2');
	abs_nullpunkt_bmp := tbitmap.Create;
	abs_nullpunkt_bmp.loadfromresourcename(hinstance, 'abs_null_bmp');
	abs_nullpunkt_Bmp.transparent := True;
	abs_nullpunkt_bewegen_bmp := tbitmap.Create;
	abs_nullpunkt_bewegen_bmp.loadfromresourcename(hinstance, 'abs_null_move_bmp');
	abs_nullpunkt_bewegen_Bmp.transparent := True;
	rel_nullpunkt_bmp := tbitmap.Create;
	rel_nullpunkt_bmp.loadfromresourcename(hinstance, 'rel_null_bmp');
	rel_nullpunkt_Bmp.transparent := True;
	masterpunkt_bmp := tbitmap.Create;
	masterpunkt_bmp.loadfromresourcename(hinstance, 'masterpunkt_bmp');
	masterpunkt_Bmp.transparent := True;
// 	runtime_bmp := tbitmap.Create;
// 	runtime_bmp.loadfromresourcename(hinstance, 'runtime');
// 	visedit_bmp := tbitmap.Create;
// 	visedit_bmp.loadfromresourcename(hinstance, 'visedit');
// 	was_zuerst_laden_bmp := tbitmap.Create;
// 	was_zuerst_laden_bmp.loadfromresourcename(hinstance, 'was_zuerst_laden');
  bmodus.Glyph.loadfromresourcename(hinstance, 'entwicklung2runtime');
  bmodus.numglyphs := 1;
  haekchen_bmp := tbitmap.Create;
  haekchen_bmp.loadfromresourcename(hinstance, 'haekchen');
  funktionspfeil_bmp := tbitmap.Create;
	funktionspfeil_bmp.loadfromresourcename(hinstance, 'funktionspfeil');

	startf_rect.left := 0;
	startf_rect.top := 120;
	startf_rect.Width := 578;
	startf_rect.Height := 200;
	rangef_rect.left := 0;
	rangef_rect.top := 100;
	rangef_rect.Width := 578;
	rangef_rect.Height := 200;
	editor_rect.left := 20;
	editor_rect.top := 10;
	editor_rect.Width := 378;
	editor_rect.Height := 310;
	editorX_rect.left := 20;
	editorX_rect.top := 30;
	editorX_rect.Width := 378;
	editorX_rect.Height := 290;
	editorX_ActivePage := 0;
	glob_changed := False;
	sperre_eingaben := sekeine;
	import_werte.dateidaten := TStringList.Create;
	ResetDevices;
	projektoptionen.kern_compiliert := id_nicht_compiliert;
	projektoptionen.visedit := False;
	projektoptionen.was_zuerst_laden := cspakma;

	elementnamen_farbe := tcolor(vali(getIniString('PAKMA.INI', 'Elementnamen_farbe', stri(cllime))));
	marken_farbe := tcolor(vali(getIniString('PAKMA.INI', 'Marken_farbe', stri(claqua))));
	pakmessx.AutoCassyS := stringtoboolean(GetIniString('PAKMA.ini', 'AutoCassyS', '1'));
	pakmessx.CassySUSB := stringtoboolean(GetIniString('PAKMA.ini', 'CassySUSB', '1'));
	pakmessx.CassySComPort := vali(GetIniString('PAKMA.ini', 'CassySComPort', '1'));
	editor_befehle := False;
	editor_normale_befehle := True;
	editor_mess_befehle := False;
	editor_variablen := True;
	editor_cursorpos := 0;
	editorX_cursorpos_Init := 0;
	editorX_cursorpos_Ausgabe := 0;
	Ablage := New(PCollectionx, Init);
  gerade_geladen := False;
  ablaufbutton_warten := False;
  ResetGitter;
  VerschiebenListe := nil;
end;

procedure Tpakmaform.ShowHint(Sender: TObject);
begin
  statusbar.panels[0].Text := Application.Hint;
end;

procedure Tpakmaform.CreateMDIChild(const Name: shortstring);
var
	Child: Tewindow;
begin
  { create a new MDI child window }
	Child := Tewindow.Create(Application);
  Child.Caption := Name;
end;

procedure Tpakmaform.mbeendenClick(Sender: TObject);
begin
  if not ((sperre_eingaben <> sekeine) or (hkern <> 0)) then Close;
end;

procedure Tpakmaform.mueberlappendClick(Sender: TObject);
begin
	Cascade;
end;

procedure Tpakmaform.mnebeneinanderClick(Sender: TObject);
begin
	Tile;
end;

procedure Tpakmaform.UpdateMenuItems(Sender: TObject);
var
	zaehler: Longint;
begin
	mnebeneinander.Enabled := (MDIChildCount > 0) and entwicklungsmodus and (hkern = 0);
	mueberlappend.Enabled := (MDIChildCount > 0) and entwicklungsmodus and (hkern = 0);
	mdrucken.Enabled := mdichildcount > 0;
	mdrucken_runtime.Enabled := mdichildcount > 0;
	bdrucken.Enabled := (mdichildcount > 0) and ((entwicklungsmodus and (hkern = 0)) or not entwicklungsmodus);
	mausgabefensterreihenfolgeaendern.Enabled := (ausgaben^.Count > 1) and entwicklungsmodus and (hkern = 0);
	mausgabefensterreihenfolgewiederherstellen.Enabled := (ausgaben^.Count > 1) and entwicklungsmodus and (hkern = 0);
	mprojektinfostarten.Enabled := strpas(projektfullfilename) <> '';
	mprojektinfostarten_runtime.Enabled := strpas(projektfullfilename) <> '';
	mvideoclipstarten.Enabled := strpas(projektfullfilename) <> '';
	mvideoclipstarten_runtime.Enabled := strpas(projektfullfilename) <> '';
	boriginal.Enabled := compiler_vorhanden or (compiliert <> id_nicht_compiliert);//mstart_original.enabled and (not bstart.down or (compiliert=id_start_original));
	//	boriginal.allowallup:=hkern=0;
	//	boriginal.down:=(was_erneut_starten=id_start_original) and (hkern<>0);
	mstart_original.Enabled := boriginal.Enabled;
	breproduktion.Enabled := compiler_vorhanden or (compiliert <> id_nicht_compiliert);//mstart_reproduktion.enabled and (not bstart.down or (compiliert=id_start_repro));
	//	breproduktion.allowallup:=hkern=0;
	//	breproduktion.down:=(was_erneut_starten=id_start_repro) and (hkern<>0);
	mstart_reproduktion.Enabled := breproduktion.Enabled;
	bmodell.Enabled := compiler_vorhanden or (compiliert <> id_nicht_compiliert);//mstart_modell.enabled and (not bstart.down or (compiliert=id_start_modell));
	//	bmodell.allowallup:=hkern=0;
	//	bmodell.down:=(was_erneut_starten=id_start_modell) and (hkern<>0);
	mstart_modell.Enabled := bmodell.Enabled;
(*	if berneutstarten.enabled and (was_erneut_starten=id_nicht_compiliert) then
	begin
		boriginal.glyph.LoadFromResourceName(hinstance,'original');
		breproduktion.glyph.LoadFromResourceName(hinstance,'repro');
		bmodell.glyph.LoadFromResourceName(hinstance,'modell');
	end;*)
	berneutstarten.Enabled := {(was_erneut_starten<>id_nicht_compiliert) and}(compiler_vorhanden or (compiliert <> id_nicht_compiliert));
	berneutstarten.down := hkern <> 0;
	merneutstarten.Enabled := berneutstarten.Enabled;
	statusbar.panels[0].Text := '';
	if hkern = 0 then
	begin
		bstart.Enabled := False;
		bstart.down := False;
    bpause.Enabled := False;
    bpause.down := False;
    beinzelschritt.Enabled := False;
		bstop.Enabled := False;
  end;

  mdatei.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
  mdatei_runtime.Enabled := sperre_eingaben = sekeine;
  mbearbeiten_standard.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
  mbearbeiten_standard_runtime.Enabled := sperre_eingaben = sekeine;
  mbearbeiten_editor.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
  mbearbeiten_rangevars.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
  mbearbeiten_ausgaben.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
  mbearbeiten_ausgaben_runtime.Enabled := sperre_eingaben = sekeine;
  moptionen_editor.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
  moptionen_rangevars.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
	meingaben.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
  meingaben_runtime.Enabled := sperre_eingaben = sekeine;
  mausgaben_standard.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
  mausgaben_ausgaben.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
  mausgaben_ausgaben_runtime.Enabled := sperre_eingaben = sekeine;
  manimation_ausgaben.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
	mverbinden_ausgaben.Enabled := (hkern = 0) and (sperre_eingaben = sekeine);
	mproglauf.Enabled := (sperre_eingaben = sekeine);
	mausgabefensterreihenfolgeaendern.Enabled := mausgabefensterreihenfolgeaendern.Enabled and (sperre_eingaben = sekeine);
	mausgabefensterreihenfolgewiederherstellen.Enabled := mausgabefensterreihenfolgewiederherstellen.Enabled and (sperre_eingaben = sekeine);
	mebenen.Enabled := sperre_eingaben = sekeine;
	mhilfe.Enabled := (((hkern = 0) and entwicklungsmodus) or not entwicklungsmodus) and (sperre_eingaben = sekeine);
	bladen.Enabled := ((entwicklungsmodus and (hkern = 0)) or not entwicklungsmodus) and (sperre_eingaben = sekeine);
	bspeichern.Enabled := (hkern = 0) and (sperre_eingaben = sekeine) and entwicklungsmodus and not cEvaluation;
	bbeenden.Enabled := (sperre_eingaben = sekeine);
	if (hkern = 0) and (sperre_eingaben = sekeine) then
	begin
		sgeschwindigkeit.Enabled := True;
		lFaktor.Enabled := sgeschwindigkeit.Enabled;
		lgeschwindigkeit.Enabled := sgeschwindigkeit.Enabled;
	end;

	bdrucken.Enabled := (sperre_eingaben = sekeine) and bdrucken.Enabled;
	bmodus.Enabled := (sperre_eingaben = sekeine) and ((entwicklungsmodus{and (hkern=0)} and (compiler_vorhanden or (compiliert <> id_nicht_compiliert))) or (not entwicklungsmodus{and not bstart.down}));
	mmodus.Enabled := bmodell.Enabled;
	mmodus_runtime.Enabled := bmodus.Enabled;
	boriginal.Enabled := (sperre_eingaben = sekeine) and boriginal.Enabled;
	breproduktion.Enabled := (sperre_eingaben = sekeine) and breproduktion.Enabled;
  bmodell.Enabled := (sperre_eingaben = sekeine) and bmodell.Enabled;
  berneutstarten.Enabled := (sperre_eingaben = sekeine) and berneutstarten.Enabled;
  sgeschwindigkeit.Enabled := (sperre_eingaben = sekeine) and sgeschwindigkeit.Enabled;
	lFaktor.Enabled := sgeschwindigkeit.Enabled;
  lgeschwindigkeit.Enabled := sgeschwindigkeit.Enabled;
	mscreenshotspeichern.Enabled := (sperre_eingaben = sekeine) and (topausgabe <> -1);
  bscreenshot.Enabled := mscreenshotspeichern.Enabled;
  bviseditladen.Enabled := mVisEditladen1.Enabled and (sperre_eingaben = sekeine);

  if Sender.ClassName <> 'Tgedit' then if (activemdichild <> NIL) and (activemdichild.ClassName = 'Tgedit') then
    begin
			tgedit(activemdichild).updatemenu(False);
			mloeschen_ausgaben.Enabled := mloeschen_ausgaben.Enabled and tgedit(activemdichild).aendern;
			mausschneiden2.Enabled := mausschneiden2.Enabled and tgedit(activemdichild).aendern;
      mkopieren2.Enabled := mkopieren2.Enabled and tgedit(activemdichild).aendern;
      meinfuegen2.Enabled := meinfuegen2.Enabled and tgedit(activemdichild).aendern;
    end;
  bausschneiden.Enabled := False;
  bkopieren.Enabled := False;
  beinfuegen.Enabled := False;
  neueelementeform.update;
//	Ebenenform.Update;
  if (activemdichild <> NIL) and not projekt_laedt_gerade and (sperre_eingaben = sekeine) and (hkern = 0) then if activemdichild.ClassName = 'Tgedit' then
    begin
			bausschneiden.Enabled := mausschneiden2.Enabled;
			bkopieren.Enabled := mkopieren2.Enabled;
			beinfuegen.Enabled := meinfuegen2.Enabled and PEbene(TGEdit(ActiveMDIChild).Ebenen.Items[TGEdit(ActiveMDIChild).AktiveEbene]).Daten.Sichtbar;
		end
		else if activemdichild.ClassName = 'Tewindow' then
		begin
			bausschneiden.Enabled := mausschneiden1.Enabled;
			bkopieren.Enabled := mkopieren1.Enabled;
			beinfuegen.Enabled := meinfuegen1.Enabled;
		end
		else if activemdichild.ClassName = 'TeXwindow' then
		begin
			bausschneiden.Enabled := mausschneiden1.Enabled;
			bkopieren.Enabled := mkopieren1.Enabled;
			beinfuegen.Enabled := meinfuegen1.Enabled;
		end;

	mfenster.Enabled := (sperre_eingaben = sekeine);
	if not closeall then
	begin
		statusbarresize(self);
    statusbardrawpanel(statusbar, statusbar.panels[0], rect(0,0,0,0));
  end;

  mGitteranzeigen.Enabled := global_zwischenspeichern and (hkern = 0) and (sperre_eingaben = sekeine) and entwicklungsmodus and (Ausgaben.Count > 0) and
    aendern_gr and TGEdit(Ausgaben.items[0]).aendern;
  mGitteranzeigen.Checked := global_zwischenspeichern and gitteranzeigen;
  mGittereigenschaften.Enabled := global_zwischenspeichern;
  bgitteranzeigen.Enabled := mGitterAnzeigen.Enabled;
  bgitteranzeigen.down := mgitteranzeigen.Checked;
  bAndereFenster.Enabled := (Ausgaben.Count > 1) and (sperre_eingaben = sekeine);
	mEbenen.Enabled := mEbenen.Enabled and (Ausgaben.Count > 0);
	bEbenenGruppen.Enabled := (Ausgaben.Count > 0 ) and (AltTopAusgabe >= 0) and (TGEdit(Ausgaben.Items[AltTopAusgabe]).EbenenGruppen.Count > 1) and (sperre_eingaben = sekeine);
	bEbenenGruppeHoch.Enabled := (Ausgaben.Count > 0 ) and (AltTopAusgabe >= 0) and (TGEdit(Ausgaben.Items[AltTopAusgabe]).GewaehlteEbenenGruppe > 0) and (sperre_eingaben = sekeine);
	bEbenenGruppeRunter.Enabled := (Ausgaben.Count > 0 ) and (AltTopAusgabe >= 0) and (TGEdit(Ausgaben.Items[AltTopAusgabe]).GewaehlteEbenenGruppe < TGEdit(Ausgaben.Items[AltTopAusgabe]).EbenenGruppen.Count - 1) and (sperre_eingaben = sekeine);
	bAusgabefensterVorher.Enabled := (Ausgaben.Count > 0 ) and (AltTopAusgabe < Ausgaben.Count - 1) and (sperre_eingaben = sekeine);
	bAusgabefensterNachher.Enabled := (Ausgaben.Count > 0 ) and (AltTopAusgabe > 0) and (sperre_eingaben = sekeine);
  SetzeTitel;
end;

procedure Tpakmaform.FormDestroy(Sender: TObject);
type
  pdevicemode = ^_devicemode;
var 
  datei: file;
	devmode: _devicemode;
begin
	(*  FreeLibrary16(pakmess_DLLHandle);*)

	Screen.OnActiveFormChange := NIL;

	dispose(varliste);{&SB128: hierher verschoben}

	{Dispose(PDrucker,Done);}
	Dispose(Feld, Dispose_Varfeld);{&CK4: neue Zeile}
	Dispose(VarlistFeld, Dispose_Varfeld);{&CK6: neue Zeile}

(*  freemem(td,255);
	freemem(pd,255);*) {&SB117: ausgeklammert}

	temp_verzeichnis_loeschen;

	abs_nullpunkt_bmp.Free;
	abs_nullpunkt_bewegen_bmp.Free;
	rel_nullpunkt_bmp.Free;
	masterpunkt_bmp.Free;
	runtime_bmp.Free;
	visedit_bmp.Free;
	was_zuerst_laden_bmp.Free;
	haekchen_bmp.Free;
	funktionspfeil_bmp.Free;
	dispose(ablage, Done);
	import_werte.dateidaten.Free;
	if (auto_farbtiefe) and (old_bitsperpixel > bitsperpixel) then
	begin
		devmode.dmSize := sizeof(devmode);
		devmode.dmBitsPerPel := old_bitsperpixel;
		devmode.dmDisplayFrequency := old_vrefresh;
		devmode.dmFields := DM_BITSPERPEL or DM_DISPLAYFREQUENCY;
		ChangeDisplaySettings(devmode, 0);
	end;
	{projektstart_abfrage:=false;} {&SB64: neu} {&SB65: wieder ausgeklammert}
//	RemoveDir(td);
end;

procedure Tpakmaform.mProgrammeditorClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).windowstate := wsnormal;
(*  if varwindow <> NIL then varwindow.Close;
	if bereichsgrenzen <> NIL then bereichsgrenzen.Close;*)
	if ewindow <> NIL then
	begin
		if ewindow.windowstate = wsminimized then ewindow.windowstate := wsnormal;
		ewindow.Show;
	end
	else ewindow := tewindow.Create(application);
end;

procedure Tpakmaform.mNeuesAusgabefenster1Click(Sender: TObject);
var 
  S: String[2];
  Ausgaben_Titel: array[0..12] of CHAR;
  fenster: tgedit;
  scr: hdc;
  message: tmessage;
  info2: tpaintstruct;
  Checked: Word;
begin{NeueAusgabe}

  Fenster := tgedit.Create(application);

  if fenster.zwischenspeichern <> global_zwischenspeichern then
  {&SB1: neu}
  begin
    fenster.zwischenspeichern := global_zwischenspeichern;
		if not global_zwischenspeichern then
    begin
      fenster.loesche_zwischenspeicherbild(fenster.animations_canvas, False);
      fenster.zeichne_zwischenspeicher(fenster.canvas, fenster.animations_canvas);
    end;
    invalidaterect(fenster.handle, NIL, False);
    fenster.nicht_paint := False;
    fenster.formpaint(self);
    fenster.neu_zeichnen;
  end;
  mbildzwischenspeicher.Checked := global_zwischenspeichern;

  fenster.optionen_diag;
end;

procedure Tpakmaform.bladenClick(Sender: TObject);
var 
  liste: pcollectionx;
  pz, pz2, pzx: Longint;
  dc: hdc;
begin
  moeffnenclick(self);
end;

procedure Tpakmaform.zwischenspeichern_umschalten;{&SB1: neu}
var 
  menu: hmenu;
  Checked: Word;
  scr: hdc;
  info2: tpaintstruct;
  {		message:tmessage;}
  fez, fez2: Longint;
begin
  global_zwischenspeichern := not global_zwischenspeichern;
  if global_zwischenspeichern then
  begin
    mbildzwischenspeicher.Checked := True;
    mbildzwischenspeicher_runtime.Checked := True;
  end
  else
  begin
    mbildzwischenspeicher.Checked := False;
    mbildzwischenspeicher_runtime.Checked := False;
  end;
  for fez := 0 to ausgaben^.Count - 1 do with tgedit(ausgaben^.items^[fez]) do
    begin
      zwischenspeichern := global_zwischenspeichern;
      if not zwischenspeichern then
      begin
        loesche_zwischenspeicherbild(animations_canvas, False);
        zeichne_zwischenspeicher(canvas, animations_canvas);
      end
      else
      begin
        oldwidth := 0;
        oldheight := 0;
        formresize(self);
      end;
{		case fenster_status of
			sw_showmaximized: message.wparam:=size_maximized;
			sw_showminimized: message.wparam:=size_minimized;
			sw_restore: message.wparam:=size_restored;
		end;
		message.lparam:=width+65536*height;}
      invalidaterect(handle, NIL, False);
      nicht_paint := False;
{		with info2 do
		begin
			hdc:=scr;
			ferase:=false;
			setrect(rcpaint,0,0,width,height);
		end;
  	paint;}
      neu_zeichnen;
      releasedc(handle, scr);
    end;
  UpdateMenuItems(self);
end;

procedure Tpakmaform.mBildzwischenspeicherClick(Sender: TObject);
begin
  zwischenspeichern_umschalten;
end;

procedure Tpakmaform.moeffnenClick(Sender: TObject);
const
	DefExt = {$ifdef usa}'pro'{$else}{$ifdef fra}'pro'{$else}'prj'{$endif}{$endif};{ PRJ}
var
	FullFileName, buf: array[0..255] of Char;
	eingabe: Integer;
	dateitest: textfile;{&CK16a: 3 neue Variablen}
	startprj: String[255];
	Konf_ladbar: Boolean;
	is_zoomed: Boolean;{&CK21a}
	ergebnis: Word;{&SB7: neu}
	messagetextstring: String;
	letzte_datei_string, temppchar, messagetext: array[0..255] of Char;
	alte_messdatei: file;
	varfile: file;
	laufwerk, tempdir, FileError: shortstring;
	datei: file;
	dateiattr: Longint;
	pz, pz2, letzte_datei_neu: Integer;
	zeige_was_zuerst_laden_dialog: Boolean;
	langername: tsearchrec;
	laenge: Cardinal;
	longdir, longfilename: PChar;
	procedure erstelle_datei(ndatei: shortstring);{&SB39c: neu}
	begin
		if not fileexists(ndatei) then
    begin
			assignfile(varfile, ndatei);
			rewrite(varfile);
			closefile(varfile);
		end;
	end;
begin{KonfLaden}

{	ladendialog.title:='Projekt laden';
	ladendialog.filename:='*.prj';
	ladendialog.filter:='Pakma Projekt (*.prj)|*.prj|Alle Dateien (*.*)|*.*';
	ladendialog.initialdir:=lade_dir;
	ladendialog.FilterIndex:=0;}

	aktuell_liniendicke := 1;{&SB102: neu}
	aktuell_linienmuster := ps_solid;

	if glob_changed and (Sender <> mbeenden) then
	{&SB51: ge‰ndert}

	begin
		eingabe := Messagedlg({$ifdef fra}'Voulez-vous sauvegarder les modifications du projet actuel ?'
			{$else}{$ifdef usa}'Do You want to save the Changes of the active Project?'
			{$else}'Wollen Sie die ƒnderungen des aktuellen Projektes speichern ?'
			{$endif}{$endif}, mtConfirmation, [mbYes, mbNo, mbCancel], 0);
		if eingabe = mrYes then
		begin
			KonfSichern;
		end;
		if eingabe = mrCancel then exit;
	end;

	if Sender = mneu then
	begin
		StartPrj := ParamStr(1);
		for pz := 1 to Length(StartPrj) do if StartPrj[pz] = '/' then StartPrj[pz] := '\';
		if pos('.', Startprj) = 0 then if FileExists(StartPrj + '.prj') then StartPrj := StartPrj + {$ifdef usa}'.pro'{$else}
				{$ifdef fra}'.pro'{$else}'.prj'{$endif}{$endif}{VU 00} else StartPrj := StartPrj + '.prv';
		StrPCopy(FullFilename, StartPrj);
		assignfile(dateitest, StartPrj);
		{$I-} reset(dateitest);{$I+}
		Konf_ladbar := (ioresult = 0);
		if not Konf_ladbar then
		begin
			if cEvaluation then Pakmaform.ShowBMPDialog;
			Konf_ladbar := oeffnenform.showmodal = mrOk;
		end
		else {$I-} closefile(dateitest);{$I+} {&CK41:fehlte. FÅhrt zu Pufferknappheit}{&CK-}
		zeige_was_zuerst_laden_dialog := True;
	end
	else if (Sender = mbeenden) or (Sender = mdatei1) then
	{&SB51: neu}
	begin
		StartPrj := zu_ladendes_projekt;
		if pos('.', Startprj) = 0 then if FileExists(StartPrj + '.prj') then StartPrj := StartPrj + {$ifdef usa}'.pro'{$else}
				{$ifdef fra}'.pro'{$else}'.prj'{$endif}{$endif}{VU 00} else StartPrj := StartPrj + '.prv';
		StrPCopy(FullFilename, StartPrj);
		assignfile(dateitest, StartPrj);
		{$I-} reset(dateitest);{$I+}
		Konf_ladbar := (ioresult = 0);
		if not Konf_ladbar then
		begin
			Konf_ladbar := oeffnenform.showmodal = mrOk;
		end
		else {$I-} closefile(dateitest);{$I+} {&CK41:fehlte. FÅhrt zu Pufferknappheit}{&CK-}
		zeige_was_zuerst_laden_dialog := True;
	end
	else

	begin
		Konf_ladbar := oeffnenform.showmodal = mrOk;
		zeige_was_zuerst_laden_dialog := False;
	end;{&CK16d:Ende}
	if Konf_ladbar then
	{&CK16e:geÑnderte Bedingung}
	begin
		screen.cursor := crhourglass;
		if hkern <> 0 then
		begin
			sendmessage(hkern, wm_fastterminatekern, 0,0);
			repeat
				application.ProcessMessages;
			until not ProjektLauf;
			updatemenuitems(self);
			set_kern_inaktiv;
		end;

		if pos('.', oeffnenform.lordner.Caption + oeffnenform.edatei.Text) = 0 then if FileExists(oeffnenform.edatei.Text + '.prj') then oeffnenform.edatei.Text := oeffnenform.edatei.Text + '.prj'
		else oeffnenform.edatei.Text := oeffnenform.edatei.Text + '.prv';
		if (Sender <> mbeenden) and (Sender <> mneu) and (Sender <> mdatei1) then strpcopy(fullfilename, oeffnenform.lordner.Caption + oeffnenform.edatei.Text);
		paksave.lade_verzeichnis := strpas(fullfilename);
		lade_dir := getdirfromfile(strpas(fullfilename));

		{$i-}
		dateiattr := getfileattributes(fullfilename);
		setfileattributes(fullfilename, faarchive);
		{$i+}

		datei_version := get_projektdateiversion(strpas(fullfilename));
		if datei_version < 2.5 then
		{&SB7: Unterscheidung der Dateiversion}
		begin
			FileError := 'Die Datei "' + StrPas(fullfilename) + '" ist keine g¸ltige ' + PAKMAName + '-Datei.' + chr(13) + 'Die Parameterliste ist:';
			for pz := 1 to ParamCount do FileError := FileError + ' ' + ParamStr(pz);
			messagedlg(FileError, mtError, [mbOK], 0);
			moeffnenclick(self);
		end
		else
		begin
			{   IF Editor <> nil then  editor^.done;} {&CK36: neue Zeile} {&SB23a: ge‰ndert}

			projekt_laedt_gerade := True;
			fenster_reihenfolge_aendern := -1;{&SB44: neu}

			aendern_gr := False;{&SB37: neu}

			glob_changed := False;

			bitmap_zaehler := 0;{&SB19: neu}
			rv_zaehler := 0;

			set_tgedit_paint(False);{&SB60b: neu}

			closeall := True;
			CloseChildren;

			altdraw1 := False;{&SB87: neu}
			altdraw2 := False;
			altdraw3 := False;
			altdraw4 := False;

			data_store := 0;{&CK52}
			draw[1] := False;{&CK52}
			draw[2] := False;{&CK52}
			draw[3] := False;{&CK52}
			draw[4] := False;{&CK52}

			temp_verzeichnis_leeren(False);{&SB28: neu}

			ResetDevices;

			closeall := False;
			clear_ramdisk;

			FindFirst(strpas(fullfilename), faanyfile, langername);
(*    getdir(0,tempdir);
		chdir(getdirfromfile(strpas(fullfilename)));
		laenge:=255;
    getmem(longdir,255);
    getmem(longfilename,255);
    strpcopy(temppchar,getdirfromfile(strpas(fullfilename)));
		getfullpathname(temppchar,laenge,longdir,longfilename);
		chdir(tempdir);*)
			startprj := getdirfromfile(strpas(fullfilename));
      if startprj[length(startprj)] <> '\' then startprj := startprj + '\';
      startprj := startprj + langername.Name;
      findclose(langername);
      strpcopy(projektfilename, langername.Name);
      StrpCopy(ProjektFullFilename, startprj);

			compiliert := id_nicht_compiliert;{&SB13: neu}

      was_erneut_starten := id_nicht_compiliert;{&SB32: neu}

      bstart.Enabled := False;
      bstart.down := False;
      merneutstarten.Enabled := False;
      laufwerk := startprj;{&SB33: neu}
      if laufwerk[1] in ['A'..'Z'] then
			begin
				datei_kopieren(laufwerk, td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp');
				strpcopy(buf, td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp');
				setfileattributes(buf, faarchive);
				if fileexists(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp') then
				begin
					ergebnis := lade_projekt(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp', zeige_was_zuerst_laden_dialog);
					datei_loeschen(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp');{&SB117: ge‰ndert}
				end
				else ergebnis := id_datei_nicht_gefunden;
			end
			else ergebnis := lade_projekt(startprj, zeige_was_zuerst_laden_dialog);
		end;
		if ergebnis = id_ok then
		{&SB7: neu}
		begin
			projektstart_abfrage := True;{&SB66: neu}

			letzte_datei_neu := 0;{&SB61: neu}
			for pz := 1 to letzte_dateien_anzahl do if gross(letzte_dateien[pz]) = gross(startprj) then letzte_datei_neu := pz;
			if letzte_datei_neu = 0 then
			begin
				if letzte_dateien_anzahl = max_letzte_dateien then
				begin
					for pz := 1 to max_letzte_dateien - 1 do letzte_dateien[pz] := letzte_dateien[pz + 1];
				end
				else
				begin
					if letzte_dateien_anzahl = 0 then mdateistrich.Visible := True;
					inc(letzte_dateien_anzahl);
					mdatei1.Visible := True;
					mdatei1_runtime.Visible := True;
				end;
			end
			else for pz := letzte_datei_neu to letzte_dateien_anzahl - 1 do letzte_dateien[pz] := letzte_dateien[pz + 1];
			letzte_dateien[letzte_dateien_anzahl] := startprj;
			{      for pz:=1 to letzte_dateien_anzahl do removemenu(submenu_datei,13,mf_byposition);}
			for pz := 1 to letzte_dateien_anzahl do
			begin
				case pz of
					1:
					begin
						mdatei1.Caption := '&1 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
						mdatei1.Visible := True;
						mdatei1_runtime.Caption := '&1 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
						mdatei1_runtime.Visible := True;
          end;
          2:
					begin
            mdatei2.Caption := '&2 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei2.Visible := True;
            mdatei2_runtime.Caption := '&2 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei2_runtime.Visible := True;
          end;
          3:
					begin
						mdatei3.Caption := '&3 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei3.Visible := True;
            mdatei3_runtime.Caption := '&3 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei3_runtime.Visible := True;
          end;
          4:
          begin
            mdatei4.Caption := '&4 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
						mdatei4.Visible := True;
            mdatei4_runtime.Caption := '&4 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei4_runtime.Visible := True;
          end;
          5:
          begin
						mdatei5.Caption := '&5 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei5.Visible := True;
            mdatei5_runtime.Caption := '&5 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei5_runtime.Visible := True;
          end;
        end;

{        strpcopy(temppchar,'&'+stri(letzte_dateien_anzahl-pz+1)+' '+gross(letzte_dateien[pz]));
				insertmenu(submenu_datei,13,mf_byposition,id_letzte_datei+pz,temppchar);}
      end;
			for pz := 1 to max_letzte_dateien do
      begin
        if not netz then {&SB82: ge‰ndert}
          writeinistring('PAKMA.ini', 'Letzte Datei' + stri(pz), letzte_dateien[pz]);
      end;

      glob_changed := False;

      erstelle_datei(editor_wrkfile);{&SB39c: neu}
      Pakglob.Create_incfiles;{&CK2:neue Zeile}
      VarlistFeld^.Rekonfigurieren;{&CK2:neue Zeile}

			//			if not projektoptionen.visedit_zuerst_laden then if hauptf_rect.zoomed then windowstate:=wsmaximized else windowstate:=wsnormal;
{			showwindow(handle,SW_Shownormal);
			if hauptf_rect.zoomed then showwindow(handle,SW_ShowMaximized)
			else setwindowpos(handle,hwindow,attr.x,attr.y,attr.w,attr.h,swp_nozorder);}
			{&SB7: ge‰ndert}
    end;

		Ebenenform.Update;
		SetzeTitel;

(*			startf_rect.left:=0;
			startf_rect.top:=120;
			rangef_rect.left:=0;
			rangef_rect.top:=100;
			editor_rect.left:=20;
			editor_rect.top:=10;
			editor_rect.width:=400;
			editor_rect.height:=300;*)
		//			boriginal.down:=false;
		//			breproduktion.down:=false;
		//			bmodell.down:=false;
		editor_cursorpos := 0;
		editorX_cursorpos_Init := 0;
		editorX_cursorpos_Ausgabe := 0;

		erstelle_datei(var_datfile);{&SB23b: neu} {&SB39c: ge‰ndert}

		for pz := 0 to ausgaben^.Count - 1 do tgedit(ausgaben^.items[pz]).updatemenu(True);

		{$i-}
		setfileattributes(fullfilename, dateiattr);
		{$i+}

(*		if compiliert<>id_nicht_compiliert then
		begin
			compiliert:=id_start_repro; //Nur Repro-Modus nach dem Laden zulassen
			breproduktion.down:=true;
		end;*)
(*    if compiliert<>id_nicht_compiliert then
		case compiliert of
			id_start_original: boriginal.down:=true;
			id_start_repro: breproduktion.down:=true;
			id_start_modell: bmodell.down:=true;
		end
		else breproduktion.down:=true;*)
		if compiliert <> id_nicht_compiliert then compiliert := was_erneut_starten;
		case compiliert of
			id_start_original: ablauf := 'Original';
			id_start_repro: ablauf := 'Reproduktion';
			id_start_modell: ablauf := 'Modell';
		end;
		gerade_geladen := True;
		updatemenuitems(self);

(*    if compiliert<>id_nicht_compiliert then
		begin
			if kern_starten then
			repeat
				application.processmessages;
			until hkern<>0;
		end;*)

		if compiliert <> id_nicht_compiliert then
		begin
			kern_starten(False);
			goto_runtimemodus;
		end
		else goto_entwicklungsmodus;

		for pz := 0 to ausgaben.Count - 1 do with tgedit(ausgaben.items[pz]) do
			begin
				oldwidth := 0;
				oldheight := 0;
				formresize(self);
			end;
	end;
	projekt_laedt_gerade := False;
	screen.cursor := crdefault;
end;

procedure Tpakmaform.mLinieClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items^[topausgabe]).ob_zlinie;
end;

procedure Tpakmaform.mRechteckClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_zrechteck;
end;

procedure Tpakmaform.mDreieckClick(Sender: TObject);
begin
	if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_dreieck;
end;

procedure Tpakmaform.mKreisClick(Sender: TObject);
begin
  if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_kreis;
end;

procedure Tpakmaform.mVektorClick(Sender: TObject);
begin
  if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_vektor;
end;

procedure Tpakmaform.mBreitpfeilClick(Sender: TObject);
begin
  if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_pfeilNeu;
end;

procedure Tpakmaform.mFederClick(Sender: TObject);
begin
  if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_feder;
end;

procedure Tpakmaform.mBitmapClick(Sender: TObject);
begin
  if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_bitmap;
end;

procedure Tpakmaform.mBenutzerdefiniertesBitmapClick(Sender: TObject);
begin
	if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_benutzer_bitmap;
end;

procedure Tpakmaform.mUhrClick(Sender: TObject);
begin
  if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_uhr;
end;

procedure Tpakmaform.mTextClick(Sender: TObject);
begin
  if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_text;
end;

procedure Tpakmaform.mRechteckketteClick(Sender: TObject);
begin
  if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_widerstandkette;
end;

procedure Tpakmaform.mReihenvektorClick(Sender: TObject);
begin
  if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_vektor_reihe;
end;

procedure Tpakmaform.mbereichsgrenzenClick(Sender: TObject);
var
	pz: Longint;
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).windowstate := wsnormal;
(*	if ewindow <> NIL then ewindow.Close;
	if varwindow <> NIL then varwindow.Close;*)
  if bereichsgrenzen <> NIL then
  begin
    if bereichsgrenzen.windowstate = wsminimized then bereichsgrenzen.windowstate := wsnormal;
    bereichsgrenzen.Show;
  end
  else bereichsgrenzen := tbereichsgrenzen.Create(application);
end;

procedure Tpakmaform.mstartwerteClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).windowstate := wsnormal;
(*	if ewindow <> NIL then ewindow.Close;
	if bereichsgrenzen <> NIL then bereichsgrenzen.Close;*)
  if varwindow <> NIL then
  begin
    if varwindow.windowstate = wsminimized then varwindow.windowstate := wsnormal;
    varwindow.Show;
  end
  else varwindow := tvarwindow.Create(application);
end;

procedure Tpakmaform.FormActivate(Sender: TObject);
var 
  msg: tmessage;
  zeige_startbild, debugfarbtiefe: Boolean;
  pz: Longint;
  datum: tdatetime;
  datum_string, bufstring: shortstring;
  varfile: file;
  visedit: Boolean;
  buf1, buf2: array[0..255] of Char;
  dc: hdc;
  devmode: _devicemode;
	dosfenster: Longint;
begin
	if not param_geladen then
	begin
		debugfarbtiefe := False;
		for pz := 1 to paramcount do if gross(ParamStr(pz)) = '/DEBUG' then debugfarbtiefe := True;
		if not debugfarbtiefe and auto_farbtiefe then
		begin
			strpcopy(buf1, pd + '\speedup.exe');
			dosfenster := winexec(buf1, sw_normal);
			if dosfenster > 32 then postmessage(dosfenster, wm_close, 0,0);
			dc := getdc(handle);
			old_bitsperpixel := GetDeviceCaps(dc, BITSPIXEL);
			old_vrefresh := GetDeviceCaps(dc, VREFRESH);
			releasedc(handle, dc);
			if old_bitsperpixel > bitsperpixel then
			begin
				devmode.dmSize := sizeof(devmode);
				devmode.dmBitsPerPel := bitsperpixel;
				devmode.dmDisplayFrequency := old_vrefresh;
				devmode.dmFields := DM_BITSPERPEL or DM_DISPLAYFREQUENCY;
				ChangeDisplaySettings(devmode, 0);
			end;
		end;

		sendmessage(hwnd_broadcast, wm_pakma2visedit, handle, 0);{&SB202: neu}

		if debug then debugform.Show;

		param_geladen := True;

		for pz := 1 to paramcount do if gross(ParamStr(pz)) = '/HTML' then html_aufruf := True;

		if cEvaluation then
		begin
			if not ((ParamCount > 0) and (ParamStr(1) >= 'A')) then ShowBMPDialog;
		end
		else
		begin
			zeige_startbild := True;{&SB124: neu}
			for pz := 1 to paramcount do if gross(ParamStr(pz)) = '/S' then zeige_startbild := False;

			if not netz then
			{&SB82: ge‰ndert}
			begin
				datum_string := GetiniString('PAKMA.ini', 'Letzter_Aufruf', '0');
				if pos('.', datum_string) = 0 then letzter_aufruf := 0
				else letzter_aufruf := strtodate(datum_string);
				datum := date;
				if datum > letzter_aufruf then if not unterdruecke_startbildschirm then if zeige_startbild then ShowBMPDialog;
			end
			else if not unterdruecke_startbildschirm then if zeige_startbild then ShowBMPDialog;
		end;

		top := (screen.Height - Height) div 2;
		left := (screen.Width - Width) div 2;

		if not netz then {&SB82: ge‰ndert}
      writeinistring('PAKMA.ini', 'Letzter_Aufruf', datetostr(datum));

    aendern_gr := True;{&SB37: neu}

    datei_loeschen(mesfile);{&SB117: ge‰ndert}

		if (ParamCount > 0) and (ParamStr(1) >= 'A') then
    begin
			moeffnenclick(mneu);
      laedt_gerade := False;
    end
    else
    begin
      tgedit.Create(application);
      laedt_gerade := False;
      aendere_hauptmenue(id_menue_ausgaben);
			Ebenenform.Update;
			SetzeTitel;
		end;

    visedit := False;
    for pz := 1 to paramcount do if gross(ParamStr(pz)) = '/VISEDIT' then visedit := True;
    if visedit and fileexists(td + '\visedit.txt') then externes_kernprogramm;

    if not fileexists(var_datfile) then
    {&SB23b: neu}
    begin
      assignfile(varfile, var_datfile);
      rewrite(varfile);
      closefile(varfile);
    end;
  end;
	updatemenuitems(self);
	SetEvent(StartEvent);
end;

procedure Tpakmaform.prepare_ramdisk;
const 
  pifchars: array[1..3] of String[208] = {&CK10a:neue Konstante}
    ('–b                              –Ä––                                                              ––  ' +
    '                                                             –––––––––––––––––––––––––––––––––––––––––––',
    '–––––––––––––––––––––––ˇP––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––––' +
    '–––––––––––––––––––––––––––––––––––––––––––––––––––––––––MICROSOFT PIFEX–á––qWINDOWS 286 3.0–£ù––––',
    '–––WINDOWS 386 3.0–ˇˇπh–êJd–2–––––––– –––––––––––––––––––––––                                     '{&CK15:geÑnd.} + '                         ');
var 
  dest: textfile;
  i, j: Integer;{&CK10b:neue Variablen}
  Source, destin, temp, shortpd, shorttd: array[0..255] of Char;
begin
  if compiler_vorhanden then
  begin
    assignfile(dest, startbat);
    rewrite(dest);
		strpcopy(temp, pd + '\');
		getshortpathname(temp, shortpd, 255);
    strpcopy(temp, td + '\');
    getshortpathname(temp, shorttd, 255);

    writeln(dest, strpas(shorttd) + '\tpcw.exe ' + ' /T' + strpas(shortpd) + ' ' + strpas(shorttd) + '\kern.pas' + ' /U' + strpas(shortpd) + ' /q >' + strpas(shorttd) + '\t.err');{&CK49c: /T geÑndert}
    closefile(dest);

    {Erzeuge PIF-Datei fÅr Fehlersuch-Batchfile} {&CK10c:5 neue Zeilen}
    assignfile(dest, td + '\tpcsuch.pif');
    rewrite(dest);
    for i := 1 to 3 do for j := 1 to 208 do if pifchars[i, j] in [#$d0, #$ef] then dec(pifchars[i, j], $D0);
    Write(dest, pifchars[1], pifchars[2], pifchars[3]);
    closefile(dest);

    {Schreibe Compiler-Optionen in config-Datei}
    assignfile(dest, td + '\tpcw.cfg');{&CK47/&CK49a: Verzeichnis!}
    rewrite(dest);
    writeln(dest, '/T' + strpas(shortpd));{&CK49b:neue Zeile}
    writeln(dest, '/U' + strpas(shortpd));
    writeln(dest, '/I' + strpas(shorttd));
    writeln(dest, '/R' + strpas(shortpd));
    closefile(dest);
  end;
end;

procedure Tpakmaform.Clear_ramdisk;
  {$V-}{Var-shortstring-öberprÅfung abschalten}
  procedure full_erase(dateiname: shortstring);
  var 
    datei: file;
  begin
    {$i-}
    assignfile(datei, dateiname);
    rewrite(Datei);
    closefile(datei);
    erase(datei);
    {$i+}
  end;
begin{clear_ramdisk}
  full_erase(kernprogramm_editorfile);{TEMP.PKP}
	full_erase(range_datfile);{TEMP.DAT}
  full_erase(range_tempfile);{RANGE.TMP}
  full_erase(graphdat_file);{GRAF.DAT}
  full_erase(var_datfile);{VAR.DAT}
  full_erase(range_wrkfile);{TEMP.DWK}
  full_erase(range_wrkfilekop);{TEMP.DW2}
  full_erase(valuefile);{VALUES}
	full_erase(exefile);{KERN.EXE}
  Ablauf := ''
end;
{clear_ramdisk}
{$V+}

procedure Tpakmaform.FormCloseQuery(Sender: TObject;
  var CanClose: Boolean);
var 
  msg: TMessage;
  eingabe: Integer;
  alt_glob_changed: Boolean;
  frage: Boolean;
  projektname: shortstring;
  pz: Longint;
  procedure check_projekt_laden;{&SB51: neu}
    (*  var task:PTaskentry;*)
  var 
    i: Integer;
  begin
    projektname := GetiniString('PAKMA.ini', 'Zu ladendes Projekt', 'N/A');
    if projektname <> 'N/A' then
    begin
      canclose := False;
      closeall := False;

      if HKern <> 0 then
      begin
(*				if messagedlg({$ifdef fra}'The active project is currently running. Shall it be stopped in order to '+
				 'load a new project?'{$else}
				 {$ifdef usa}'The active project is currently running. Shall it be stopped in order to '+
				 'load a new project?'
				 {$else}'Das aktive Projekt l‰uft gerade. Soll es beendet werden, damit ein neues Projekt'+
				 ' geladen werden kann?'{$endif}{$endif},mtconfirmation,[mbyes,mbno],0)=mrno then
				 begin
					 if not netz then writeinistring('PAKMA.ini','Zu ladendes Projekt','N/A');
					 exit;
				 end
				 else*)
        begin
          sendmessage(hkern, wm_fastterminatekern, 0,0);
          repeat
            application.ProcessMessages;
					until not ProjektLauf;
        end;
      end;
      if Hkern = 0 then

      begin
        zu_ladendes_projekt := projektname;

        if pos(' /VISEDIT', gross(zu_ladendes_projekt)) <> 0 then
        {&SB124: neu}
        begin
          Delete(zu_ladendes_projekt, pos(' /VISEDIT', gross(zu_ladendes_projekt)), 9);
          if gross(zu_ladendes_projekt) <> gross(strpas(projektfullfilename)) then moeffnenclick(mbeenden);
          if fileexists(td + '\visedit.txt') then externes_kernprogramm;
        end
        else moeffnenclick(mbeenden);
      end;

      if not netz then {&SB82: ge‰ndert}
        writeinistring('PAKMA.ini', 'Zu ladendes Projekt', 'N/A');
    end
    else
    begin
      if hkern > 0 then
			begin
				FortlaufendeAufnahme := False;
        sendmessage(hkern, wm_fastterminatekern, 0,0);
        endmeldung(msg);
        hkern := 0;
        //				messagebeep(0);
      end;
      Canclose := True;
      closeall := True;
    end;
  end;
begin{Canclose}
  if sperre_eingaben <> sekeine then
  begin
    canclose := False;
    exit;
  end;
(*	if hkern<>0 then
	begin
		sendmessage(hkern,wm_fastterminatekern,0,0);
		endmeldung(msg);
		hkern:=0;
	end;*)

  alt_glob_changed := glob_changed;{&SB54: neu}

  savefiles;

  if alt_glob_changed then
  {&SB54: ge‰ndert}

  begin{glob_changed}
    frage := True;{&SB124: neu}
    projektname := GetiniString('PAKMA.ini', 'Zu ladendes Projekt', 'N/A');
    if projektname <> 'N/A' then
    begin
      zu_ladendes_projekt := projektname;
      if pos(' /VISEDIT', gross(zu_ladendes_projekt)) <> 0 then
      begin
        Delete(zu_ladendes_projekt, pos(' /VISEDIT', gross(zu_ladendes_projekt)), 9);
        if gross(zu_ladendes_projekt) = gross(strpas(projektfullfilename)) then frage := False;
      end;
    end;
    if frage then eingabe := Messagedlg({$ifdef fra}'Voulez-vous sauvegarder les modifications du projet actuel?'
        {$else}
        {$ifdef usa}'Do You want to save the Changes of the current Project?'
        {$else}'Wollen Sie die ƒnderungen des aktuellen Projektes speichern ?'
        {$endif}{$endif}, mtConfirmation, [mbYes, mbNo, mbCancel], 0)
    else eingabe := id_no;
    if Eingabe = id_yes then if not KonfSichern then eingabe := id_cancel;{&SB7: ge‰ndert}
    if Eingabe = id_cancel then
    begin
      Canclose := False;
      closeall := False;
    end
    else check_projekt_laden;
  end
  {glob_changed}
  else check_projekt_laden;
  if closeall then
  begin
    if hkern <> 0 then
    begin
      sendmessage(hkern, wm_fastterminatekern, 0,0);
      endmeldung(msg);
      hkern := 0;
    end;
    if hvisedit <> 0 then sendmessage(hvisedit, wm_pakma2visedit, 0,0);
    aendern_gr := False;
    for pz := 0 to ausgaben^.Count - 1 do
    begin
      tgedit(ausgaben^.items[pz]).aendern := False;
      tgedit(ausgaben^.items[pz]).nicht_paint := False;
    end;
    glob_changed := False;
    projektfullfilename := '';
    SetzeTitel;
    closechildren;
  end;
end;

procedure tpakmaform.closechildren;
var 
  pz: Longint;
begin
  if bereichsgrenzen <> NIL then
  begin
		bereichsgrenzen.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until bereichsgrenzen = NIL;
	end;
	if varwindow <> NIL then
	begin
		varwindow.bOKClick(Self);
    repeat
      application.ProcessMessages;
    until varwindow = NIL;
  end;
	if ewindow <> NIL then
	begin
		ewindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until ewindow = NIL;
	end;
	if exwindow <> NIL then
	begin
		exwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until exwindow = NIL;
	end;
	for pz := ausgaben^.Count - 1 downto 0 do
	begin
    tgedit(ausgaben^.items[ausgaben^.Count - 1]).windowstate := wsnormal;
    tgedit(ausgaben^.items[ausgaben^.Count - 1]).Close;
	end;
end;

procedure Tpakmaform.externes_kernprogramm;
var
	Source: textfile;
	aut, autofunktionen: String;
begin
	if not entwicklungsmodus then
    if MessageDlg(
    {$ifdef usa}
   'A new core program has just been created in VisEdit. But PAKMA runs in runtime mode. Change PAKMA to development mode?'
    {$else}
    'In VisEdit wurde gerade ein neues Kernprogramm erzeugt, PAKMA l‰uft aber im Sofortstart-Modus. Soll in den Entwicklungsmodus gewechselt werden?'
    {$endif}
    , mtConfirmation, [mbYes, mbNo], 0) = mrYes then

		goto_entwicklungsmodus
	else Exit;
	if not fileexists(td + '\visedit.txt') then Messagedlg({$ifdef fra}'There is no external Core available.'
      {$else}{$ifdef usa}'There is no external Core available.'
      {$else}'Es ist kein externes Kernprogramm verf¸gbar.'{$endif}{$endif},
      mtInformation, [mbOK], 0)
  else
  begin
    //		if windowstate=wsminimized then showwindow(handle,sw_restore);

		if ewindow <> NIL then
		{&SB76: neu}
		begin
			ewindow.meditortext.Lines.savetofile(kernprogramm_editorfile);
			create_wrk(@ewindow.AutoFunktionen, '');
    end;
    speichere_editor(td + '\kern.alt', True);

    datei_kopieren(td + '\visedit.txt', kernprogramm_editorfile);

		if ewindow <> NIL then
    {&SB76: ausgeklammert}
    begin
			create_wrk(@ewindow.AutoFunktionen, '');
      mprogrammeditorclick(self);
    end
    else
    {&SB73: neu}
    begin
      autofunktionen := '{P   1}{Editor-Einstellungen=I1K1S1A1F1}';
      assignfile(Source, editor_wrkfile);{&CK27:Prozedur erweitert / Anfang}
      {$I-} reset(Source);{$I+}
      if ioresult = 0 then
			begin
        repeat
					readln(Source, aut);
          if pos('Editor-Einstellungen', aut) > 0 then autofunktionen := aut;
        until (COPY(aut, 3,4) > '   1') or EOF(Source);
        closefile(Source);
      end;{&CK27:Ende}
			create_wrk(NIL, autofunktionen);
    end;

    fPakrang.check_prgfile;{&SB76: neu}
    fPakrang.Write_wrkfile;
    Pakglob.Create_incfiles;
    VarlistFeld^.Rekonfigurieren;
		if Ewindow <> NIL then Ewindow.formactivate(self);

    compiliert := id_nicht_compiliert;

    externe_variablen;{&SB75: neu}

		if {projektoptionen.visedit and }fileexists(td + '\projekt_.ved') then
		begin
			datei_kopieren(td + '\projekt_.ved', td + '\' + getnamewithoutextfromfile(strpas(projektfullfilename)) + '.ved');
      datei_loeschen(td + '\projekt_.ved');
    end;

		editor_cursorpos := 0;
		editorX_cursorpos_Init := 0;
		editorX_cursorpos_Ausgabe := 0;
		if ewindow <> NIL then ewindow.meditortext.SelStart := 0;
    autocreate_schieber;
  end;
end;

procedure Tpakmaform.externe_variablen;{&SB75: neu}
const
  entry = 40;
type 
  pstring = ^String;
var 
	Source, dest_range, dest_var, source_var: textfile;
  c: Integer;
  vartext, line, Name, bezeichner, vorgabes, zeitstring, t0string, tendestring: String;
	msg: tmessage;
  varliste: pcollectionx;
  pz: Longint;
  exists: Boolean;
  temppstring: pstring;
begin
  if not entwicklungsmodus then exit;

  assignfile(dest_var, var_datfile);{&SB79: hierhier verschoben}

	datei_loeschen(var_datfile);{&SB117: ge‰ndert}

  if fileexists(td + '\var.tmp') then
  begin
    assignfile(Source, td + '\var.tmp');
    reset(Source);
		{    assignfile(dest_range,range_datfile);}

(*   varliste:=new(pcollection,init(variable_maxanzahl,10)); {&SB78: neu}
	 {$I-} reset(dest_var); {$I+}
	 IF ioresult=0 THEN
	 BEGIN
		 WHILE NOT eof(dest_var) DO
		 BEGIN    { Datei lesen }
			 readln(dest_var, line);
			 temppstring:=new(pstring);
			 temppstring^:=COPY(line,1,entry);
			 varliste^.insert(temppstring);
		 END;     { Datei lesen }
	 END;

    append(dest_var);*) {&SB79: ausgeklammert}

    rewrite(dest_var);{&SB79: neu}

    while not EOF(Source) do
    begin
      readln(Source, vartext);
      Name := wertx('||', vartext, 1);
      bezeichner := wertx('||', vartext, 2);
      vorgabes := wertx('||', vartext, 3);
(*      reset(dest_range);
      for c:=1 to 3*max+4 do readln(dest_range,line);
      if line<>'' then Messagedlg(handle, {$ifdef usa}'The maximum number of Output Variables is reached already.'
                  {$else}{$ifdef fra}'Le nombre maximum des variables de sortie est dÈj‡ atteint.Apurer Tableau des variables!'
									{$else}
									'Die Maximalanzahl f¸r Ausgabevariablen ist bereits erreicht. Ggf. Variablenliste bereinigen!'{$endif}
                  {$endif},{$ifdef usa}'Too many Variables'{$else}{$ifdef fra}'Trop de Variables'
									{$else}'Zuviele Variablen!'{$endif}{$endif}
						,mb_IconInformation+mb_Systemmodal)
      else
			begin
        append(dest_range);
        line:=convert_umlaute(name)+'='+bezeichner;
        WHILE length(line)<entry*5 DO line:=line+' ';
				FOR c:=1 TO 3 DO writeln(dest_range, line);
      END;*)

      while length(Name) < entry do Name := Name +' ';
      line := Name;
      while length(bezeichner) < entry do bezeichner := bezeichner + ' ';
      line := line + bezeichner;
      while length(vorgabes) < entry do vorgabes := vorgabes + ' ';
      line := line + vorgabes + vorgabes + vorgabes;

(*      exists:=false; {&SB78: neu}
			for pz:=0 to varliste^.count-1 do if pstring(varliste^.items^[pz])^=name then exists:=true;*) {&SH79: ausgeklammert}

      writeln(dest_var, line);{&SB79: ge‰ndert}
		end;
    closefile(Source);
    {    closefile(dest_range);}
		closefile(dest_var);

		assignfile(source_var, range_datfile);{&SB86: neu}
    assignfile(dest_var, td + '\range.tmp');
    reset(source_var);
    rewrite(dest_var);
    zeitstring := 't';
    for pz := 1 to entry - 1 do zeitstring := zeitstring + ' ';
    t0string := 't0';
    for pz := 1 to entry - 2 do t0string := t0string + ' ';

    tendestring := 'tEnde';{&SB89: neu}
    for pz := 1 to entry - 5 do tendestring := tendestring + ' ';

    repeat
      readln(source_var, line);

      if copy(line, 1,entry) = zeitstring then line := copy(line, 1,entry * 2) + t0string + tendestring + copy(line, entry * 4,entry);
      {&SB89: ge‰ndert}

      writeln(dest_var, line);
    until EOF(source_var);
    closefile(source_var);
    closefile(dest_var);
		datei_kopieren(td + '\range.tmp', range_datfile);

    datei_loeschen(td + '\range.tmp');{&SB117: ge‰ndert}

		fpakrang.write_wrkfile;

(*    for pz:=0 to varliste^.count-1 do {&SB78: neu}
		begin
			dispose(varliste^.items^[pz]);
			varliste^.items^[pz]:=nil;
		end;
		dispose(varliste,done);*) {&SB79: ausgeklammert}
  end;
end;

procedure Tpakmaform.mneuClick(Sender: TObject);
var 
  alte_messdatei, varfile: file;
  eingabe, pz, pz2: Integer;
begin{NeuKonf}
  if glob_changed then eingabe := Messagedlg({$ifdef fra}'Voulez_vous sauvegarder les modifications du projet actuel?'
      {$else}{$ifdef usa}'Do You want to save the Changes of the current Project?'
      {$else}'Wollen Sie die ƒnderungen des aktuellen Projektes speichern ?'{$endif}{$endif},
			mtConfirmation, [mbYes, mbNo], 0)
  else eingabe := id_no;
  if eingabe = id_yes then KonfSichern;
  if Messagedlg({$ifdef fra}'Voulez-vous vraiement effacer tous les fichiers?'
    {$else}
    {$ifdef usa}'Do You really want to delete all Data?'
    {$else}'Wollen Sie tats‰chlich alle Daten lˆschen ?'{$endif}{$endif},
    mtConfirmation, [mbYes, mbNo], 0) = id_yes then
  begin{EnableMenuItem(GetMenu(handle), cm_restart, MF_grayed);} {VU 01} {&CK} {&SB32: ausgeklammert}

		projektoptionen.kern_compiliert := id_nicht_compiliert;
    projektstart_abfrage := True;{&SB67a: neu}

    fenster_reihenfolge_aendern := -1;{&SB44: neu}

    closeall := True;
    CloseChildren;
    clear_ramdisk;

(*if fileexists(mesfile) then {&SB7: neu}
	 begin
		 assignfile(alte_messdatei,mesfile);
		 erase(alte_messdatei);
	 end;*)

    temp_verzeichnis_leeren(False);{&SB28: neu}
    varlistfeld^.rekonfigurieren;

    compiliert := id_nicht_compiliert;{&SB13: neu}

		was_erneut_starten := id_nicht_compiliert;{&SB32: neu}

		PAKMAEinstellungenForm.rGenaueExceptions.Checked := True;
		PAKMAEinstellungenForm.rUngenaueExceptions.Checked := False;

    merneutstarten.Enabled := False;

		assignfile(varfile, var_datfile);{&SB23b: neu}
    rewrite(varfile);
    closefile(varfile);

		startf_rect.left := 0;
		startf_rect.top := 120;
		startf_rect.Width := 578;
		startf_rect.Height := 200;
		rangef_rect.left := 0;
		rangef_rect.top := 100;
		rangef_rect.Width := 578;
		rangef_rect.Height := 200;
		editor_rect.left := 20;
		editor_rect.top := 10;
		editor_rect.Width := 378;
		editor_rect.Height := 310;
		editorX_rect.left := 20;
		editorX_rect.top := 30;
		editorX_rect.Width := 378;
		editorX_rect.Height := 290;
		editorX_ActivePage := 0;
		editor_befehle := False;
		editor_normale_befehle := True;
		editor_mess_befehle := False;
		editor_variablen := True;
		editor_cursorpos := 0;
		editorX_cursorpos_Init := 0;
		editorX_cursorpos_Ausgabe := 0;

		mgraphendatenimmerzeichnen.Checked := False;
		mGraphendatenimmeraktualisieren.Checked := True;
		mgraphendatenimmerzeichnen_runtime.Checked := False;

		strcopy(ProjektFullFilename, '');
		strcopy(ProjektFilename, '');

		glob_changed := False;

    bitmap_zaehler := 0;{&SB19: neu}
    rv_zaehler := 0;

    altdraw1 := False;{&SB87: neu}
    altdraw2 := False;
    altdraw3 := False;
		altdraw4 := False;

    ResetGitter;
    Ebenenform.Update;
    SetzeTitel;

		ResetDevices;

    projektoptionen.kern_compiliert := id_nicht_compiliert;
    projektoptionen.visedit := False;
    projektoptionen.was_zuerst_laden := cspakma;

    sgeschwindigkeit.position := 20;
    gerade_geladen := False;
    meditieren_grclick(self);
    meditierenclick(self);
    updatemenuitems(self);
    closeall := False;
  end;
end;

procedure Tpakmaform.FormClose(Sender: TObject; var Action: TCloseAction);
begin
	closeall := True;
	closechildren;
	dispose(ausgaben, done);
	CloseHandle(StartEvent);
{	if hvisedit<>0 then sendmessage(hvisedit,wm_pakma2visedit,0,0);}
  //	if not netz then writeinistring('PAKMA.ini','Pakma aktiv','Nein');
end;

procedure Tpakmaform.letzte_datei_laden(nr: Byte);{&SB61: neu}
begin
  {$i-} {&SB85: neu}
	chdir(letzte_dateien[nr][1] + ':\');
  {$i+}

  if (ioresult = 0) and fileexists(letzte_dateien[nr]) then
  {&SB85: ge‰ndert}

  begin
    zu_ladendes_projekt := letzte_dateien[nr];
    moeffnenclick(mdatei1);
  end
  else Messagedlg({$ifdef fra}'The wanted project has not been found. Please insert the propper disk or CD-ROM.'
      {$else}{$ifdef usa}'The wanted project has not been found. Please insert the propper disk or CD-ROM.'
      {$else}'Das gew¸nschte Projekt wurde nicht gefunden. Bitte evtl. richtige Diskette oder CD-ROM einlegen.'
      {$endif}{$endif}, mtError, [mbOK], 0);

	chdir(td);{&SB85: neu}
end;

procedure Tpakmaform.mdatei1Click(Sender: TObject);
begin
  letzte_datei_laden(letzte_dateien_anzahl);
end;

procedure Tpakmaform.mdatei2Click(Sender: TObject);
begin
  letzte_datei_laden(letzte_dateien_anzahl - 1);
end;

procedure Tpakmaform.mdatei3Click(Sender: TObject);
begin
  letzte_datei_laden(letzte_dateien_anzahl - 2);
end;

procedure Tpakmaform.mdatei4Click(Sender: TObject);
begin
  letzte_datei_laden(letzte_dateien_anzahl - 3);
end;

procedure Tpakmaform.mdatei5Click(Sender: TObject);
begin
  letzte_datei_laden(letzte_dateien_anzahl - 4);
end;

procedure tpakmaform.reduziere_fenster(var msg: tmessage);
begin
	if ewindow <> NIL then ewindow.bOKClick(Self);
	if exwindow <> NIL then exwindow.bOKClick(Self);
	if varwindow <> NIL then varwindow.bOKClick(Self);
  if bereichsgrenzen <> NIL then bereichsgrenzen.bOKClick(Self);
end;

procedure Tpakmaform.Check_Schiebernamen;{&CK33e:neue Prozedur}
var 
  wrk: textfile;
  zeile: shortstring;
  i, s1, s2, s3, p, q: Integer;
begin
  FillChar(TabSchieber, SizeOf(TabSchieber), #0);
  assignfile(wrk, editor_wrkfile);
  {$I-} reset(wrk);{$I+}
  if ioresult = 0 then
  begin
    repeat
      readln(wrk, zeile);
      s1 := pos('schieber(', zeile);
      if s1 <> 0 then if zeile[s1 - 1] in ['0'..'9', 'a'..'z'] then s1 := 0;
      s2 := pos('schalter(', zeile);
      if s2 <> 0 then if zeile[s2 - 1] in ['0'..'9', 'a'..'z'] then s2 := 0;
      s3 := pos('taster(', zeile);
      if s3 <> 0 then if zeile[s3 - 1] in ['0'..'9', 'a'..'z'] then s3 := 0;
      if (s1 <> 0) or (s2 <> 0) or (s3 <> 0) then
      begin
        if s1 = 0 then s1 := 255;
        if s2 = 0 then s2 := 255;
        if s3 = 0 then s3 := 255;
        if s1 > s2 then s1 := s2;
        if s3 > s1 then Delete(zeile, 1,s1 + 8)
        else Delete(zeile, 1,s3 + 6);
        p := pos('{', zeile);
        q := pos('}', zeile);
        val(copy(zeile, 1,p - 1), i, s1);
        TabSchieber[i].Name := copy(zeile, p + 1,q - p - 1);
      end;
    until EOF(wrk);
    closefile(wrk);
  end;
end;


function Tpakmaform.Check_Schieber: Boolean;{&CK34d:neue Funktion}
var 
  i: Integer;
  Fenster: tGEdit;
  Fehler: shortstring;
  _Fehler: array[0..255] of Char;
  Eingabe: Integer;
  pz: Longint;
  procedure Eintragen(Teil: PSchieber);
    {wird auch fÅr andere PElement-Typen durchlaufen, jedoch nur die kompatible IF-Abfrage!}
  var 
    i: Integer;
    _s: array[0..20] of Char;
  begin
    if Teil^.Typ = Ed_Schieber then for i := 1 to Max_Schieber do 
      begin
        StrPCopy(_s, TabSchieber[i].Name);
        if StrIComp(Teil^.Eigen.Varname, _s) = 0 then TabSchieber[i].PtrSchieber := Teil;
      end;
  end;
begin
  for i := 1 to Max_Schieber do TabSchieber[i].PtrSchieber := NIL;
  if topausgabe <> -1 then
  begin
    Fenster := ausgaben.items[topausgabe];
    if Fenster <> NIL then for pz := 0 to fenster.liste^.Count - 1 do eintragen(fenster.liste^.items[pz]);;
    Fehler := '';
    for i := 1 to Max_Schieber do if (TabSchieber[i].Name <> '') and (TabSchieber[i].PtrSchieber = NIL) then Fehler := Fehler + ' "' + TabSchieber[i].Name + '"  ';
    {$ifdef fra}StrPCopy(_Fehler, 'Dans le fenÍtre active ca n''existe pas les suivantes curseurs: ' + Fehler + #13 + ' Continuer possible, mais leurs value est 0.');{$else}
    {$ifdef usa}StrPCopy(_Fehler, 'The active Output Window doesn''t contain the following scrollbar(s): ' + #13 + 'When continuing these scrollbars will have value of 0.' + Fehler);
    {$else} StrPCopy(_Fehler, 'Im aktuellen Ausgabefenster fehlen folgende Schieber: ' + Fehler + #13 + 'Beim Programmlauf werden diese Schieber durch den Wert 0 ersetzt.');{$endif}{$endif}
    if Fehler <> '' then Eingabe := Messagedlg(_Fehler, mtError, [mbOK, mbCancel], 0);
    Check_Schieber := (Fehler = '') or (Eingabe = mrOk);
  end;
end;

procedure Tpakmaform.Cancel_kern(var Msg: TMessage);
begin
  messagebeep(0);
  postMessage(HWnd(-1), wm_pause, 0, 0);
end;

procedure Tpakmaform.mSchieberClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items^[topausgabe]).schieber(id_Schieber);
end;

procedure Tpakmaform.mSchalterClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items^[topausgabe]).schieber(id_schalter);
end;

procedure Tpakmaform.mTasterClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items^[topausgabe]).schieber(id_taster);
end;

procedure Tpakmaform.mBalkendarstellungClick(Sender: TObject);
var 
  TNeu: PBalken;
  pos1, Pos2: TPoint;
begin{Balkendarstellung}
  if topausgabe <> -1 then
  begin
    tgedit(ausgaben^.items^[topausgabe]).Loesche_Markierungen;
    pos1.x := 50;
    pos1.y := 150;
    pos2.x := 279;
    pos2.y := 219;
    Tneu := New(PBalken, Init(Pos1, pos2, tgedit(ausgaben^.items^[topausgabe]).linienfarbe, tgedit(ausgaben^.items^[topausgabe]).fuellfarbe, True, ausgaben^.items^[topausgabe]));
    tneu.Name := pakmaform.getNewElementName(tneu);
    if Tneu^.eigenschaften(@self) then tgedit(ausgaben^.items^[topausgabe]).liste^.insert(Tneu);
    invalidaterect(tgedit(ausgaben^.items^[topausgabe]).handle, NIL, True);
		updatewindow(tgedit(ausgaben^.items^[topausgabe]).handle);
    tgedit(ausgaben^.items^[topausgabe]).neu := tneu;
    tgedit(ausgaben^.items^[topausgabe]).updatemenu(False);
  end;
end;

procedure Tpakmaform.mZeigerinstrumentClick(Sender: TObject);
var 
  TNeu: PZeiger;
  pos1, Pos2: TPoint;
begin{Zeigerinstrument}
  if topausgabe <> -1 then
  begin
    tgedit(ausgaben^.items^[topausgabe]).Loesche_Markierungen;
    pos1.x := 150;
    pos1.y := 50;
    pos2.x := 450;
    pos2.y := 175;
    Tneu := New(PZeiger, Init(Pos1, pos2, tgedit(ausgaben^.items^[topausgabe]).linienfarbe, tgedit(ausgaben^.items^[topausgabe]).fuellfarbe, True, ausgaben^.items^[topausgabe]));
    tneu.Name := pakmaform.getNewElementName(tneu);
    if Tneu^.eigenschaften(@self) then tgedit(ausgaben^.items^[topausgabe]).liste^.insert(Tneu);
    invalidaterect(tgedit(ausgaben^.items^[topausgabe]).handle, NIL, True);
    updatewindow(tgedit(ausgaben^.items^[topausgabe]).handle);
    tgedit(ausgaben^.items^[topausgabe]).neu := tneu;
    tgedit(ausgaben^.items^[topausgabe]).updatemenu(False);
  end;
end;

procedure Tpakmaform.mGraphendarstellungClick(Sender: TObject);
var 
  TNeu: PGrafenfenster;
  pos1, Pos2: TPoint;
begin{Graphendarstellung}
  if topausgabe <> -1 then
  begin
    tgedit(ausgaben^.items^[topausgabe]).Loesche_Markierungen;
    pos1.x := 100;
    pos1.y := 50;
    pos2.x := 399;
    pos2.y := 249;
    Tneu := New(PGrafenfenster, Init(Pos1, pos2, tgedit(ausgaben^.items^[topausgabe]).linienfarbe, tgedit(ausgaben^.items^[topausgabe]).fuellfarbe, True, ausgaben^.items^[topausgabe]));
    tneu.Name := pakmaform.getNewElementName(tneu);
    if Tneu^.eigenschaften(@self) then tgedit(ausgaben^.items^[topausgabe]).liste^.insert(Tneu);
    invalidaterect(tgedit(ausgaben^.items^[topausgabe]).handle, NIL, True);
    updatewindow(tgedit(ausgaben^.items^[topausgabe]).handle);
    tgedit(ausgaben^.items^[topausgabe]).neu := tneu;
    tgedit(ausgaben^.items^[topausgabe]).updatemenu(False);
  end;
end;

procedure Tpakmaform.mGrossanzeigeClick(Sender: TObject);
var 
  TNeu: PGrossanzeige;
  pos1, Pos2: TPoint;
begin{Grossanzeige}
  if topausgabe <> -1 then
  begin
    tgedit(ausgaben^.items^[topausgabe]).loesche_markierungen;
    pos1.x := 150;
    pos1.y := 50;
    pos2.x := 300;
    pos2.y := 90;
    Tneu := New(PGrossanzeige, Init(Pos1, pos2, tgedit(ausgaben^.items^[topausgabe]).linienfarbe, tgedit(ausgaben^.items^[topausgabe]).fuellfarbe, True, ausgaben^.items^[topausgabe]));
    tneu.Name := pakmaform.getNewElementName(tneu);
    if Tneu^.eigenschaften(@self) then tgedit(ausgaben^.items^[topausgabe]).liste^.insert(Tneu);
    invalidaterect(tgedit(ausgaben^.items^[topausgabe]).handle, NIL, True);
    updatewindow(tgedit(ausgaben^.items^[topausgabe]).handle);
    tgedit(ausgaben^.items^[topausgabe]).neu := tneu;
    tgedit(ausgaben^.items^[topausgabe]).updatemenu(False);
  end;
end;

procedure Tpakmaform.set_TGedit_paint(nicht_paint: Boolean);{&SB1: neu}
var 
  pz: Longint;
begin
  for pz := 0 to ausgaben^.Count - 1 do tgedit(ausgaben^.items[pz]).nicht_paint := nicht_paint;
end;

procedure Tpakmaform.Startaufruf(var msg: tmessage);

  procedure umbenennen(s, d: shortstring);
  var 
    fs, fd: file;
    e: Integer;
  begin
    assignfile(fs, s);
    {$I-} reset(fs);{$I+}
    if ioresult = 0 then
    begin
      closefile(fs);
      assignfile(fd, d);
			rewrite(fd);
      closefile(fd);

      datei_loeschen(d);{&SB117: ge‰ndert}

      {$I-} rename(fs, d);{$I+}
      e := ioresult;
    end;
  end;
  procedure St_aufruf;
  var 
    _str: array[0..255] of Char;
    Mssg: TMsg;
    ExecRes: Integer;
  begin
    if read_errorfile then
    begin
      Enabled := True;
      SetFocus;
			if tabschieber[1].PtrSchieber <> NIL then pschieber(tabschieber[1].ptrschieber).S_Schieber.SetFocus;
			strpcopy(_str, exefile + ' ' + stri(get16bithandle(pakmaform.handle)) + ' ' + stri(compiliert) + ' ' + strr(1 / (exp((sgeschwindigkeit.Position / 10) * ln(10)) / 100),
				- 1) + ' ' + stri(Integer(checkstartwerte)) + ' ' + stri(Integer(pakmessx.AutoCassySOK)));
      ExecRes := WinExec(_str, sw_hide);
      if ExecRes > 32 then
      begin
        {            WHILE GetModuleUsage(ExecRes) > 0 DO}
        begin
          if PeekMessage(Mssg, 0,0,0,pm_remove) then 
          begin
            DispatchMessage(Mssg);
          end;
        end;
      end;
      timer.Enabled := False;
    end;
    Lock_Startaufruf := False;{&CK14}
  end;
begin{Startaufruf} {&CK14}
  if compiler_nicht_gefunden then timer.Enabled := False
  else
  begin
    //		Messagebeep(0);
    if not Lock_Startaufruf then 
    begin 
      Lock_Startaufruf := True;
      St_aufruf 
    end;
  end;
end;{Startaufruf}

function Tpakmaform.read_errorfile: Boolean;
var
	Source, dest: textfile;
	line, nextline, l2: shortstring;
	c: Integer;
	msg: TMessage;{&CK10e:neue Zeile}
	runtime_error: Boolean;{&CK10f:neue Zeile}
	GridRect: TGridRect;
begin
  runtime_error := False;{&CK10g:neue Zeile}
  assignfile(Source, fehlerfile);
  {$I-} reset(Source);{$I+}
	if ioresult = 0 then
	begin
		for c := 1 to 2 do readln(Source, line);
		if not EOF(Source) then
		begin
			readln(Source, nextline);
			if nextline[2] = 'P' then
			begin
				timer.Enabled := False;
				Enabled := True;
				assignfile(dest, editor_msgfile);
				rewrite(dest);
				runtime_error := pos('Target address', line) > 0;{&CK10h:neu}
				if runtime_error then l2 := COPY(nextline, 2,6)
				else
				begin
					{&CK10i:Bedingung neu}
						l2 := COPY(nextline, 1,7) + COPY(line, POS('Error', line), length(line)) + ': ' + #13;{&CK10j:CR neu}
					readln(Source, line);
	//				if runtime_error then l2 := l2 + copy(line, 2,length(line)) + ' in:' + #13;{&CK10k:neu}
					c := 1;
					while line[c] = ' ' do INC(c);
					c := c - 7;
					line := COPY(nextline, 8, length(nextline));
					if c >= 0 then INSERT('<<-?->>', line, c);{&CK10l:Bedingung neu}
					l2 := l2 + line;
					Delete(l2, 2,1);
				end;
				writeln(dest, l2);
				closefile(dest);

				compiliert := id_nicht_compiliert;
				if not entwicklungsmodus then goto_entwicklungsmodus;
				if (l2[2] = 'X') or (l2[2] = 'I') then mKernprogrammErweiterungClick(Self) else mprogrammeditorclick(self);
			end;
			if nextline[2] = 'R' then
			begin
				timer.Enabled := False;
				Enabled := True;
				assignfile(dest, range_msgfile);
				rewrite(dest);
				l2 := COPY(line, pos('Error', line), length(line));
				writeln(dest, l2);
				closefile(dest);
				compiliert := id_nicht_compiliert;
				if not entwicklungsmodus then goto_entwicklungsmodus;
				mbereichsgrenzenclick(self);
				if vali(trim(COPY(nextline, 3,4))) <> 0 then MessageDlg(
        {'Die '+trim(COPY(nextline, 3,4))+'. Zeile der Bereichsgrenzen ist fehlerhaft! Bitte korrigieren.'}
        'The line '+trim(COPY(nextline, 3,4))+' of scope limits is incorrect! Please correct it!'
        , mtError, [mbOK], 0);
			end;
			if nextline[2] = 'V' then
			begin
				timer.Enabled := False;
				Enabled := True;
				assignfile(dest, var_msgfile);
				rewrite(dest);
				writeln(dest, {$ifdef fra}'Definition incomplËte des Variables dans les Valeurs de dÈpart!'
					{$else}{$ifdef usa}'Incomplete Definition of Variables in the Start Values!'
					{$else}'Unvollst‰ndige Variablendefinition in den Startwerten!'{$endif}{$endif});
				l2 := COPY(nextline, 3,4) + ' . Variable: ' + COPY(line, pos('Error', line), length(line));{&CK29:Zeile erweitert}
				writeln(dest, l2);
				closefile(dest);
				compiliert := id_nicht_compiliert;
				if not entwicklungsmodus then goto_entwicklungsmodus;
				mstartwerteclick(self);
				GridRect.Left := 4;
				GridRect.Top := vali(trim(COPY(nextline, 3,4)));
				GridRect.Right := GridRect.Left;
				GridRect.Bottom := GridRect.Top;
				VarWindow.sgVars.Selection := GridRect;
				MessageDlg(
        {'Der neue Wert in der '+trim(COPY(nextline, 3,4))+'. Zeile der Startwerte ist fehlerhaft! Bitte korrigieren.'}
        'The new value in line '+trim(COPY(nextline, 3,4))+' is incorrect. Please correct it!', mtError, [mbOK], 0);
			end;
			if not (nextline[2] in ['P', 'R', 'V']) then
			begin
				timer.Enabled := False;
				Enabled := True;
				Messagedlg({$ifdef fra}'Erreur d''ordre gÈnÈral.'
					{$else}{$ifdef usa}'There is a general Error.'
					{$else}'Es ist ein allgemeiner Fehler aufgetreten.'{$endif}{$endif},
					mtError, [mbOK], 0);
			end;
			if not runtime_error and (pos('P  00', nextline) = 0) then Ablauf := '';{&CK10m}{&CK25: Bedingung erweitert}
			read_errorfile := False;
		end
		else read_errorfile := True;
		closefile(Source);
	end
	else read_errorfile := False;
end;

function Tpakmaform.Kern_Freigabe;{&CK23: neue Funktion}
var
  Freigabe: Boolean;
  msg: TMessage;
begin
  Freigabe := True;
  if hkern <> 0 then if messagedlg({$ifdef fra}'Programme central en cours. Doit-il Ítre interrompu pour lancer un nouveau?'
      {$else}{$ifdef usa}'Core program is running. Do you want to end it to start a new one?'
      {$else}'Kernprogramm l‰uft noch. Soll es beendet werden, um ein neues zu starten?'
      {$endif}{$endif}, mtConfirmation, [mbYes, mbNo], 0) = id_yes then
    begin
      sendmessage(HKern, wm_FastTerminateKern, 0, 0);{&CK26a:HKern!}
      hkern := 0;
(*				 IF hkern<>0
					 THEN
						 CASE messagedlg({$ifdef fra}'Ne trouve plus le programme central. Possible que '+
											'le systËme soit instable. Voulez vous sauvegarder MAITENANT le projet actuel?'
							 {$else}
							 {$ifdef usa}'Can''t find core program any more. The system '+
											'might be instable. Do you want to save the current project NOW?'
							 {$else}'Finde Kernprogramm nicht mehr. Mˆglicherweise ist das System instabil. '+
											'Wollen Sie das aktuelle Projekt JETZT speichern?' {$endif}{$endif},
											mterror,[mbyes,mbno,mbcancel],0)
						 OF id_yes: begin
									KonfSichern;
									hkern:=0;
									end;
								id_no: hkern:=0;
								id_cancel: Freigabe:=false;
								end;*)
    end
    else Freigabe := False;
  Kern_Freigabe := Freigabe;
end;

function Tpakmaform.KonfSichern: Boolean;
var 
  ergebnis: Word;
  messagetextstring: String;
  messagetext: array[0..255] of Char;
  laufwerk: shortstring;
  datei: file;
begin{KonfSichern}
	if cEvaluation then
	begin
		MessageDlg(
    {$ifdef usa} 'Saving the project with ' {$else}'Das Speichern von Projekten ist mit '{$endif}
    + PAKMAName +
    {$ifdef usa} ' is impossible.' {$else}' leider nicht mˆglich.'{$endif}
    , mtInformation, [mbOK], 0);
		exit;
	end;
	if Strlen(ProjektFullfilename) = 0 then ergebnis := idNo{&SB7: ge‰ndert}
	else
  begin
    if datei_version = pakma_version then ergebnis := idYes
    else
    begin
      ergebnis := idYes;{&SB101: neu}

      if datei_version > pakma_version then
      begin
        messagetextstring := {$ifdef fra}'This file was already saved with a newer version of Pakma (' + strr(datei_version, 2) + '). ' +
          'If this file was overwritten now, not all options of this new version can be saved. Should the file be overwritten?'
          {$else}{$ifdef usa}'This file was already saved with a newer version of Pakma (' + strr(datei_version, 2) + '). ' +
          'If this file was overwritten now, not all options of this new version can be saved. Should the file be overwritten?'
          {$else}'Diese Datei hat PAKMA ' + strr(datei_version, 2) +
          '-Format. Durch ‹berschreiben kˆnnen Optionen der neuen Version verloren- gehen. Dennoch ¸berschreiben?'
          {$endif}{$endif};
        ergebnis := Messagedlg(messagetextstring, mtConfirmation, [mbYes, mbNo, mbCancel], 0);
      end
      else if datei_version < 2.5 then
      begin
        messagetextstring := {$ifdef fra}'This file was already saved with an older version of Pakma (2.40).' +
          'If this file was overwritten now, it can not be load with Pakma 2.40 any more. Should the file be overwritten?'
          {$else}{$ifdef usa}'This file was already saved with an older version of Pakma (2.40).' +
          'If this file was overwritten now, it can not be load with Pakma 2.40 any more. Should the file be overwritten?'
          {$else}'Diese Datei hat PAKMA 2.40-Format. Durch ‹berschrieben kann PAKMA 2.40 sie nicht mehr ' + 'laden. Dennoch ¸berschreiben?'{$endif}{$endif};
        ergebnis := Messagedlg(messagetext, mtConfirmation, [mbYes, mbNo, mbCancel], 0);
      end;
    end;
  end;
  if ergebnis = idYes then
  begin
    screen.cursor := crhourglass;
    if bereichsgrenzen <> NIL then
    begin
			bereichsgrenzen.bOKClick(Self);
      repeat
        application.ProcessMessages;
      until bereichsgrenzen = NIL;
    end;
    if varwindow <> NIL then
    begin
      varwindow.bOKClick(Self);
      repeat
        application.ProcessMessages;
      until varwindow = NIL;
    end;
		if ewindow <> NIL then
		begin
			ewindow.bOKClick(Self);
			repeat
				application.ProcessMessages;
			until ewindow = NIL;
		end;
		if exwindow <> NIL then
		begin
			exwindow.bOKClick(Self);
			repeat
				application.ProcessMessages;
			until exwindow = NIL;
		end;
		glob_changed := False;
		with hauptf_rect do
    {&CK20c: 2 neue Zeilen}
    begin 
      left := pakmaform.left;
      top := pakmaform.top;
      Width := pakmaform.Width;
      Height := pakmaform.Height;
      zoomed := iszoomed(handle);
    end;{ck22a:zoomed!}

    laufwerk := strpas(projektfullfilename);{&SB33: neu}
    if laufwerk[1] in ['A'..'Z'] then
    begin
      speichere_projekt(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp', True);
      if fileexists(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp') then
      begin
        if datei_kopieren(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp', laufwerk) <> mrOk then
        begin
          messagedlg('Das Projekt kann nicht gespeichert werden, weil nicht gen¸gend Platz vorhanden oder der Datentr‰ger nicht beschreibbar ist!', mtError, [mbOK], 0);
          mspeichernunterclick(self);
          exit;
        end;
        datei_loeschen(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp');{&SB117: ge‰ndert}
      end;
    end
    else speichere_projekt(strpas(projektfullfilename), True);
    screen.cursor := crdefault;
  end;

  konfsichern := (ergebnis <> idCancel);{&SB7: neu}
  if ergebnis = idNo then konfsichern := Konfspeichern(False);
  updatemenuitems(self);
end;{KonfSichern}

function Tpakmaform.KonfSpeichern(mit_kern: Boolean): Boolean;
const
	DefExt = {$ifdef usa}'pro'{$else}{$ifdef fra}'pro'{$else}'prj'{$endif}{$endif};{PRJ}
var
  FullFileName: array[0..255] of Char;
  ergebnis: Byte;
  laufwerk, ts, alt_projektfullfilename: shortstring;
  datei: file;
  letzte_datei_neu, letzte_datei_nr, pz, pz2: Integer;
  procedure setletztedatei(nr: Byte);
  begin
    case nr of
      1:
      begin
        mdatei1.Caption := '&1 ' + gross(letzte_dateien[letzte_dateien_anzahl - nr]);
        mdatei1_runtime.Caption := '&1 ' + gross(letzte_dateien[letzte_dateien_anzahl - nr]);
      end;
      2:
      begin
        mdatei2.Caption := '&2 ' + gross(letzte_dateien[letzte_dateien_anzahl - nr]);
        mdatei2_runtime.Caption := '&2 ' + gross(letzte_dateien[letzte_dateien_anzahl - nr]);
      end;
			3:
      begin
				mdatei3.Caption := '&3 ' + gross(letzte_dateien[letzte_dateien_anzahl - nr]);
				mdatei3_runtime.Caption := '&3 ' + gross(letzte_dateien[letzte_dateien_anzahl - nr]);
      end;
      4:
			begin
				mdatei4.Caption := '&4 ' + gross(letzte_dateien[letzte_dateien_anzahl - nr]);
				mdatei4_runtime.Caption := '&4 ' + gross(letzte_dateien[letzte_dateien_anzahl - nr]);
			end;
		end;
	end;
begin{KonfSpeichern}
	if cEvaluation then
	begin
		MessageDlg(
   {$ifdef usa} 'Saving the project with ' {$else}'Das Speichern von Projekten ist mit '{$endif}
    + PAKMAName +
    {$ifdef usa} ' is impossible.' {$else}' leider nicht mˆglich.'{$endif}
    , mtInformation, [mbOK], 0);
		exit;
	end;
	if bereichsgrenzen <> NIL then bereichsgrenzen.bOKClick(Self);
  if varwindow <> NIL then varwindow.bOKClick(Self);
	if ewindow <> NIL then
	begin
		ewindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until ewindow = NIL;
	end;
	if exwindow <> NIL then
	begin
		exwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until exwindow = NIL;
	end;
alt_projektfullfilename := strpas(projektfullfilename);
(*	if mit_kern then speicherndialog.title:='Runtime-Projekt ('+ablauf+') speichern unter' else speicherndialog.title:='Projekt speichern unter';
	speicherndialog.filename:=strpas(projektfullfilename);
	speicherndialog.filter:='Pakma Projekt (*.prj)|*.prj';
	speicherndialog.initialdir:=lade_dir;*)

	chdir(lade_dir);{&SB91: neu}

  if speichernform.showmodal = mrOk then
  begin
    screen.cursor := crhourglass;
    strpcopy(fullfilename, speichernform.lordner.Caption + speichernform.edatei.Text);
    if bereichsgrenzen <> NIL then
    begin
			bereichsgrenzen.bOKClick(Self);
      repeat
        application.ProcessMessages;
      until bereichsgrenzen = NIL;
    end;
    if varwindow <> NIL then
    begin
      varwindow.bOKClick(Self);
      repeat
        application.ProcessMessages;
      until varwindow = NIL;
    end;
		if ewindow <> NIL then
		begin
			ewindow.bOKClick(Self);
			repeat
				application.ProcessMessages;
			until ewindow = NIL;
		end;
		if exwindow <> NIL then
		begin
			exwindow.bOKClick(Self);
			repeat
				application.ProcessMessages;
			until exwindow = NIL;
		end;
		glob_changed := False;
    with hauptf_rect do
    {&CK20b: 2 neue Zeilen}
    begin 
      left := pakmaform.left;
      top := pakmaform.top;
      Width := pakmaform.Width;
      Height := pakmaform.Height 
    end;

    laufwerk := strpas(fullfilename);{&SB33: neu}
    if laufwerk[1] in ['A'..'Z'] then
    begin
      ergebnis := speichere_projekt(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp', False);
      if fileexists(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp') then
      begin
        if datei_kopieren(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp', laufwerk) <> mrOk then
        begin
          messagedlg('Das Projekt kann nicht gespeichert werden, weil nicht gen¸gend Platz vorhanden oder der Datentr‰ger nicht beschreibbar ist!', mtError, [mbOK], 0);
          mspeichernunterclick(self);
          exit;
        end;
        datei_loeschen(td + '\' + getnamewithoutextfromfile(laufwerk) + '.tmp');{&SB117: ge‰ndert}
      end;
    end
    else ergebnis := speichere_projekt(strpas(fullfilename), False);

    if ergebnis <> id_ok then konfspeichern := konfspeichern(mit_kern)
    else
    begin
(*Stream^.KonfigSpeichern;
			AusgabenSpeichern;
			Dispose(Stream,Done);*)

      Strpcopy(ProjektFilename, getnamefromfile(speichernform.lordner.Caption + speichernform.edatei.Text));
      StrCopy(ProjektFullFilename, FullFilename);

      for pz := 1 to letzte_dateien_anzahl do if gross(letzte_dateien[pz]) = gross(alt_projektfullfilename) then
        begin
          for pz2 := pz to letzte_dateien_anzahl - 1 do letzte_dateien[pz2] := letzte_dateien[pz2 + 1];
          letzte_dateien[letzte_dateien_anzahl] := 'N/A';
          dec(letzte_dateien_anzahl);
        end;
      for pz := 1 to letzte_dateien_anzahl do if gross(letzte_dateien[pz]) = gross(strpas(projektfullfilename)) then
        begin
          for pz2 := pz to letzte_dateien_anzahl - 1 do letzte_dateien[pz2] := letzte_dateien[pz2 + 1];
          letzte_dateien[letzte_dateien_anzahl] := 'N/A';
          dec(letzte_dateien_anzahl);
        end;
      if letzte_dateien_anzahl = max_letzte_dateien then for pz2 := 1 to letzte_dateien_anzahl - 1 do letzte_dateien[pz2] := letzte_dateien[pz2 + 1]
      else inc(letzte_dateien_anzahl);
      letzte_dateien[letzte_dateien_anzahl] := strpas(projektfullfilename);

      mdatei1.Visible := False;
      mdatei2.Visible := False;
      mdatei3.Visible := False;
      mdatei4.Visible := False;
      mdatei5.Visible := False;
      mdatei1_runtime.Visible := False;
      mdatei2_runtime.Visible := False;
      mdatei3_runtime.Visible := False;
      mdatei4_runtime.Visible := False;
      mdatei5_runtime.Visible := False;
      mdateistrich.Visible := True;
      for pz := 1 to letzte_dateien_anzahl do
      begin
        case pz of
          1:
          begin
            mdatei1.Caption := '&1 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei1.Visible := True;
            mdatei1_runtime.Caption := '&1 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei1_runtime.Visible := True;
          end;
          2:
          begin
            mdatei2.Caption := '&2 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei2.Visible := True;
            mdatei2_runtime.Caption := '&2 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei2_runtime.Visible := True;
          end;
          3:
          begin
            mdatei3.Caption := '&3 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei3.Visible := True;
            mdatei3_runtime.Caption := '&3 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei3_runtime.Visible := True;
          end;
          4:
          begin
            mdatei4.Caption := '&4 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei4.Visible := True;
            mdatei4_runtime.Caption := '&4 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei4_runtime.Visible := True;
          end;
          5:
          begin
            mdatei5.Caption := '&5 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei5.Visible := True;
            mdatei5_runtime.Caption := '&5 ' + gross(letzte_dateien[letzte_dateien_anzahl - pz + 1]);
            mdatei5_runtime.Visible := True;
          end;
        end;
      end;

      for pz := 1 to max_letzte_dateien do
      begin
        if not netz then {&SB82: ge‰ndert}
          writeinistring('PAKMA.ini', 'Letzte Datei' + stri(pz), letzte_dateien[pz]);
      end;
    end;
    konfspeichern := True;

    SetzeTitel;

    screen.cursor := crdefault;
  end
  else konfspeichern := False;{&SB7: neu}
  updatemenuitems(self);
end;{KonfSpeichern}

procedure Tpakmaform.mspeichernClick(Sender: TObject);
var
	ergebnis: Longint;
	msg: tmessage;
	datei: file;
begin
	if cEvaluation then
	begin
		MessageDlg(
    {$ifdef usa} 'Saving the project with ' {$else}'Das Speichern von Projekten ist mit '{$endif}
    + PAKMAName +
    {$ifdef usa} ' is impossible.' {$else}' leider nicht mˆglich.'{$endif}
    , mtInformation, [mbOK], 0);
		exit;
	end;
	if bereichsgrenzen <> NIL then bereichsgrenzen.bOKClick(Self);
	if varwindow <> NIL then varwindow.bOKClick(Self);
	if ewindow <> NIL then
	begin
		ewindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until ewindow = NIL;
	end;
	if exwindow <> NIL then
	begin
		exwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until exwindow = NIL;
	end;
	if projektoptionen.kern_compiliert <> id_nicht_compiliert then
	begin
		if compiliert = id_nicht_compiliert then
    begin
(*			if merneutstarten.enabled then pakmaform.merneutstartenclick(self) else pakmaform.mstart_reproduktionclick(self);
			repeat
				application.processmessages;
			until not Timer.enabled;
			if compiliert<>id_nicht_compiliert then
			begin
				repeat
					application.processmessages;
				until hkern<>0;
				sendmessage(hkern,wm_fastterminatekern,0,0);
				endmeldung(msg);
				set_kern_inaktiv;
			end;*)
      if kern_starten(True) then
      begin
        assignfile(datei, td + '\t.err');
        repeat
          application.ProcessMessages;
          {$i-}
          reset(datei);
          {$i+}
        until ioresult = 0;
        closefile(datei);
        if read_errorfile then compiliert := id_start_repro 
        else compiliert := id_nicht_compiliert;
      end
      else compiliert := id_nicht_compiliert;
    end;
    if compiliert <> id_nicht_compiliert then
    begin
			if not checkstartwerte then ergebnis :=
          messagedlg('Die Startwerte enthalten neben reinen Zahlen auch Formeln und/oder Variablenbez¸ge. Zum Bearbeiten der Startwerte im Sofortstart-Modus sind allerdings nur Zahlen erlaubt. Startwerte jetzt ‰ndern?',
          mtConfirmation, [mbYes, mbNo, mbCancel], 0)
      else ergebnis := mrNo;
      if ergebnis = mrYes then
      begin
        mstartwerteclick(self);
        exit;
      end
      else if ergebnis = mrCancel then exit;
    end
    else
    begin
      messagedlg('Das Kernprogramm konnte nicht compiliert werden! Das Projekt wurde deswegen nicht gespeichert.', mtError, [mbOK], 0);
			exit;
    end;
  end;
  konfsichern;
end;

procedure Tpakmaform.mspeichernunterClick(Sender: TObject);
begin
  konfspeichern(False);
end;

procedure Tpakmaform.mstart_modellClick(Sender: TObject);
var 
	sstr: array[0..80] of Char;
	c: Integer;
  _hwnd: String[10];{&CK26e:neu}
  Mssg: TMsg;
  ExecRes, pz, pz2: Integer;
  graph_zuruecksetzen: Boolean;
  msg: tmessage;
  ergebnis: Boolean;
begin
  bmodell.down := True;
  if animationselementeuebersichtform.showing then animationselementeuebersichtform.hide;
  if bereichsgrenzen <> NIL then
  begin
    bereichsgrenzen.bOKClick(Self);
    repeat
      application.ProcessMessages;
		until bereichsgrenzen = NIL;
  end;
  if varwindow <> NIL then
  begin
    varwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
    until varwindow = NIL;
	end;
	if ewindow <> NIL then
	begin
		ewindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until ewindow = NIL;
	end;
	if exwindow <> NIL then
	begin
		exwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until exwindow = NIL;
	end;
	Enabled := False;
	if hkern <> 0 then
	begin
		sendmessage(hkern, wm_fastterminatekern, 0,0);
		repeat
			application.ProcessMessages;
		until not ProjektLauf;
		updatemenuitems(self);
    set_kern_inaktiv;
	end;
  if hkern = 0 then
  begin
    berneutstarten.Enabled := False;
		mstart_original.Enabled := False;
    boriginal.Enabled := False;
    mstart_reproduktion.Enabled := False;
    breproduktion.Enabled := False;
    mstart_modell.Enabled := False;
    bmodell.Enabled := False;
    compiler_nicht_gefunden := False;
    {  projektstart_abfrage:=true;} {&SB64: neu} {&SB66: wieder ausgeklammert}

    if not check_restart(id_start_modell, graph_zuruecksetzen) then
    {&SB13: neu}
    begin
      statusbar.panels[0].Text := 'Kernprogramm wird umgesetzt, Ablauf als Modell - Bitte warten...';
      BeendeHilfe;
      SaveFiles;
      if not Check_files then Warnung(handle, wng_prg_nicht_kompl)
      else if Kern_Freigabe then
      begin
        if auto_call then mstartwerteclick(self);
        {clear_errorfile;}
        Check_Schiebernamen;{&CK33c:neue Zeile}

        if graph_zuruecksetzen then for pz := 0 to ausgaben^.Count - 1 do
          begin
						for pz2 := 0 to tgedit(ausgaben^.items[pz]).liste^.Count - 1 do if pelement(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.typ = ed_graph then
                pgrafenfenster(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.First := True;
            tgedit(ausgaben^.items[pz]).nicht_paint := False;
            tgedit(ausgaben^.items[pz]).repaint(msg);
					end;

(*				str(get16bithandle(handle),_hwnd);                     {&CK26f:neu}
				strpcopy(sstr,compiler+ ' 1 1 '+_hwnd); {&CK26g:_hwnd!}*)
        Ablauf := 'Modell';
        {VU 01}
        {					EnableMenuItem(getMenu(handle), cm_restart, MF_enabled);} {&SB32: ausgeklammert}
(*				ExecRes:=WinExec(sstr, sw_hide);
				IF ExecRes > 32 THEN*)
        was_erneut_starten := id_start_modell;{&SB32: neu}
        if compiliert = id_nicht_compiliert then ergebnis := kern_starten(True)
        else ergebnis := True;
        if ergebnis then
        begin
          {					WHILE GetModuleUsage(ExecRes) > 0 DO}
          begin
            compiliert := id_start_modell;{&SB13: neu}

            (*        	set_tgedit_paint(false); {&SB1: neu}*)

            if PeekMessage(Mssg, 0,0,0,pm_remove) then 
            begin
              DispatchMessage(Mssg);
            end;
          end;
        end;
        Lock_Startaufruf := False;{&CK14}
        timer.Enabled := True;

        (*				set_tgedit_paint(false); {&SB1: neu}*)
      end;
      {%B6 auskommentiert}
{Erstellen einer Kopie des Bereichsgrenzenfiles
								ƒnderung 3.3.93 von H.Reichelt/C.Nieke }
      {datei_kopieren(range_wrkfile,range_wrkfilekop); }
    end;

    if was_erneut_starten <> id_nicht_compiliert then merneutstarten.Enabled := True;
    if compiliert = id_nicht_compiliert then statusbar.panels[0].Text := '';
    //	boriginal.glyph.LoadFromResourceName(hinstance,'original');
    //	breproduktion.glyph.LoadFromResourceName(hinstance,'repro');
    //	if was_erneut_starten=id_start_modell then bmodell.glyph.LoadFromResourceName(hinstance,'modell_hell') else bmodell.glyph.LoadFromResourceName(hinstance,'modell');
    //	bmodell.down:=was_erneut_starten=id_start_modell;
	end
  else Enabled := True;
end;

function Tpakmaform.check_restart(modus: Byte; var graph_zuruecksetzen: Boolean): Boolean;{&SB13: neu}
var
  check: file;
  sstr: array[0..255] of Char;
  Mssg: TMsg;
  ExecRes, pz, pz2: Integer;
  msg: tmessage;
  datei: textfile;
begin
  {  projektstart_abfrage:=true;} {&SB64: neu} {&SB66: wieder ausgeklammert}

	erstelle_kern_elementindex;
	if not Check_DoppelteVariablen or not InitDevices(modus) then
	begin
		compiliert := id_nicht_compiliert;
		check_restart := True;
		Enabled := True;
		UpdateMenuItems(Self);
		exit;
	end;
	if not fileexists(td + '\temp.pkp') then
	begin
		if modus = id_start_original then FreeDevices;
		compiliert := id_nicht_compiliert;
		check_restart := True;
		Enabled := True;
		messagedlg(
    {$ifdef usa}
    'The core program can''t be compiled, therefore the project can''t be started.'
    {$else}
    'Das Kernprogramm konnte nicht compiliert werden! Das Projekt kann deswegen nicht gestartet werden.'
    {$endif}
    , mtError, [mbOK], 0);
		UpdateMenuItems(Self);
		exit;
	end;
	graph_zuruecksetzen := True;
	BeendeHilfe;
	savefiles;
	if compiliert <> modus then check_restart := False
	else
	begin
		check_restart := True;
		if Ablauf <> '' then if Kern_Freigabe then
			begin
				if PeekMessage(Mssg, 0,0,0,pm_remove) then DispatchMessage(Mssg);
				if fileexists(exefile) then
				begin
					Check_Schiebernamen;

					if graph_zuruecksetzen then for pz := 0 to ausgaben^.Count - 1 do
						begin
							for pz2 := 0 to tgedit(ausgaben^.items[pz]).liste^.Count - 1 do if pelement(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.typ = ed_graph then
									pgrafenfenster(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.First := True;
							tgedit(ausgaben^.items[pz]).nicht_paint := False;
							tgedit(ausgaben^.items[pz]).repaint(msg);
						end;

					graph_zuruecksetzen := False;

					was_erneut_starten := modus;{&SB32: neu}
					strpcopy(sstr, exefile + ' ' + stri(get16bithandle(handle)) + ' ' + stri(compiliert) + ' ' + strr(1 / (exp((sgeschwindigkeit.Position / 10) * ln(10)) / 100),
						- 1) + ' ' + stri(Integer(checkstartwerte)) + ' ' + stri(Integer(pakmessx.AutoCassySOK)));
					ExecRes := WinExec(sstr, sw_hide);
					if ExecRes > 32 then
					begin
						{						WHILE GetModuleUsage(ExecRes) > 0 DO}
						begin
							compiliert := modus;{&SB13: neu}

							(*  					set_tgedit_paint(false); {&SB1: neu}*)

(*              if PeekMessage(Mssg, 0,0,0,pm_remove) then
							begin
								DispatchMessage(Mssg);
							end;*)
						end;
					end;

					(*					set_tgedit_paint(false); {&SB1: neu}*)
				end;
			end
			else else check_restart := False;
	end;
end;

procedure Tpakmaform.mstart_reproduktionClick(Sender: TObject);
var
	s: shortstring;
	sstr: array[0..80] of Char;
	_hwnd: String[10];{&CK26h:neu}
	c: Integer;
	Mssg: TMsg;
	ExecRes, pz, pz2: Integer;
	graph_zuruecksetzen: Boolean;
	altspeed: Real48;
	msg: tmessage;
	ergebnis: Boolean;
begin
	breproduktion.down := True;
	//	enabled:=false;
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.hide;
	if bereichsgrenzen <> NIL then
	begin
		bereichsgrenzen.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until bereichsgrenzen = NIL;
	end;
	if varwindow <> NIL then
	begin
		varwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until varwindow = NIL;
	end;
	if ewindow <> NIL then
	begin
		ewindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until ewindow = NIL;
	end;
	if exwindow <> NIL then
	begin
		exwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until exwindow = NIL;
	end;
	if hkern <> 0 then
	begin
		sendmessage(hkern, wm_fastterminatekern, 0,0);
		repeat
			application.ProcessMessages;
		until not ProjektLauf;
		updatemenuitems(self);
		set_kern_inaktiv;
	end;
	if hkern = 0 then
	begin
		berneutstarten.Enabled := False;
		mstart_original.Enabled := False;
		boriginal.Enabled := False;
		mstart_reproduktion.Enabled := False;
		breproduktion.Enabled := False;
		mstart_modell.Enabled := False;
		bmodell.Enabled := False;
		compiler_nicht_gefunden := False;
		{  projektstart_abfrage:=true;} {&SB64: neu} {&SB66: wieder ausgeklammert}

    BeendeHilfe;
    SaveFiles;
    if auto_call then mstartwerteclick(self);

    {        if start_repro.showmodal=mrok then}
    begin
      speed := 1 / (exp((sgeschwindigkeit.Position / 10) * ln(10)) / 100);
      {(exp(((sgeschwindigkeit.max div 2 - sgeschwindigkeit.position)/10)*ln(10));}
      s := strr(speed, 2);

			{clear_errorfile;}

      if not check_restart(id_start_repro, graph_zuruecksetzen) then
      {&SB105: ge‰ndert}
      begin
        if not Check_files then Warnung(handle, wng_prg_nicht_kompl)
        else if Kern_Freigabe then
        begin
          statusbar.panels[0].Text := 'Kernprogramm wird umgesetzt, Ablauf als Reproduktion - Bitte warten...';
          Check_Schiebernamen;{&CK33d:neue Zeile}

          if graph_zuruecksetzen then for pz := 0 to ausgaben^.Count - 1 do
            begin
              for pz2 := 0 to tgedit(ausgaben^.items[pz]).liste^.Count - 1 do if pelement(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.typ = ed_graph then
									pgrafenfenster(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.First := True;
              tgedit(ausgaben^.items[pz]).nicht_paint := False;
              tgedit(ausgaben^.items[pz]).repaint(msg);
            end;

(*					str(get16bithandle(handle),_hwnd);                   {&CK26i:neu}
					s:=compiler+' 2 '+s+' '+_hwnd;        {&CK26j:hwnd!}*)
          StrPCopy(sstr, s);
          Ablauf := 'Reproduktion';
          {VU 01}
          {					EnableMenuItem(GetMenu(handle), cm_restart, MF_enabled);} {&SB32: ausgeklammert}
(*					ExecRes:=WinExec(sstr, sw_hide);
					IF ExecRes > 32 THEN*)
          was_erneut_starten := id_start_repro;{&SB32: neu}
					if compiliert = id_nicht_compiliert then ergebnis := kern_starten(True)
          else ergebnis := True;
          if ergebnis then
          begin
            {						WHILE GetModuleUsage(ExecRes) > 0 DO}
            begin
              compiliert := id_start_repro;{&SB13: neu}

              (*  					set_tgedit_paint(false); {&SB1: neu}*)

              if PeekMessage(Mssg, 0,0,0,pm_remove) then 
              begin
                DispatchMessage(Mssg);
              end;
            end;
          end;
          Lock_Startaufruf := False;{&CK14}
          timer.Enabled := True;

          (*					set_tgedit_paint(false); {&SB1: neu}*)
        end;
      end;
      {%B6 auskommentiert}
{Erstellen einer Kopie des Bereichsgrenzenfiles
								ƒnderung 3.3.93 von H.Reichelt/C.Nieke }
      {datei_kopieren(range_wrkfile,range_wrkfilekop);   }
    end;

		if was_erneut_starten <> id_nicht_compiliert then merneutstarten.Enabled := True;
		if compiliert = id_nicht_compiliert then statusbar.panels[0].Text := '';
    //	boriginal.glyph.LoadFromResourceName(hinstance,'original');
    //	if was_erneut_starten=id_start_repro then breproduktion.glyph.LoadFromResourceName(hinstance,'repro_hell') else breproduktion.glyph.LoadFromResourceName(hinstance,'repro');
    //	bmodell.glyph.LoadFromResourceName(hinstance,'modell');
    //	breproduktion.down:=was_erneut_starten=id_start_repro;
  end;
end;

procedure Tpakmaform.startmeldung(var Msg: TMessage);
var 
  s: shortstring;
  datei: file;
  adv: Boolean;
  Mssg: TMsg;
  pz, pz2: Integer;
	ergebnis: Longint;
  procedure CallStart(P: tgedit);
  begin{CallStart}
    p.Start;
    p.updatemenu(False);
    {&SB110: ge‰ndert};
    p.nicht_paint := False;
		p.startvorbereitung;
    p.nicht_paint := True;
  end;{CallStart}
  procedure check_startbutton_down;
  var 
		liste: TStringList;
    zaehler: Longint;
    down: Boolean;
	begin
    liste := TStringList.Create;
    liste.loadfromfile(editor_wrkfile);
		zaehler := 0;
    down := True;
    repeat
			if (pos('START__', gross(liste.Strings[zaehler])) <> 0) or (pos('ABLAUF', gross(liste.strings[zaehler])) <> 0) then down := False;
			inc(zaehler);
		until not down or (zaehler = liste.Count);
		if down then SendMessage(HKern, wm_startknopf, 1, 0);
		liste.Free;
		bstart.down := down;
		enable_startschieber(bstart.down);
	end;
begin
	AblaufCounter := 0;
	for pz := 0 to ausgaben^.Count - 1 do
	begin
		tgedit(ausgaben^.items[pz]).neu := NIL;
		tgedit(ausgaben^.items[pz]).loesche_markierungen;
(*    aendern_gr:=true;
		tgedit(ausgaben^.items[pz]).redraw(true);
		aendern_gr:=false;*)
	end;
	HKern := Msg.WParam;{&CK26k:neu}
	if compiliert = id_start_repro then sendMessage(HKern, wm_kerngeschwindigkeit, sgeschwindigkeit.position, 0);
	s := {$ifdef fra}'Lancer le programme en '
		{$else}{$ifdef usa}'Run the Program as '
		{$else}'Start des Programmes als '{$endif}{$endif} + Ablauf;
	statusbar.panels[0].Text := s;
	Feld^.Rekonfigurieren;{&CK2:neue Zeile, berechnet die aktuelle Struktur des Variablenfeldes}

	adv := False;
	if (roll and (data_store > 0)) then
	begin
		data_store := data_store + 1;
		if data_store > 4 then data_store := 1;
		adv := True;
	end;

	if zeige_dialog_graphdaten and (CheckFile(valuefile) and CheckFile(range_wrkfile) and CheckFile(graphdat_file)) then
	{&SB129: ge‰ndert}
	begin
		if (startdialog.showmodal <> mrCancel) and Check_schieber then
		{&CK34b:IF-Bedingung ergÑnzt}
		begin
			{				 Set_Kern_aktiv;} {&CK5a:hier richtig}
			draw[0] := True;{der aktuelle Durchlauf wird immer gezeichnet !}
			case data_store of
{%B6 Bei den folgenden filecopy¥s range_wrkfile nach range_wrkfilekop
					 ge‰ndert}
				1:
				begin
					datei_kopieren(valuefile, values_1);
					datei_kopieren(range_wrkfilekop, dat_1);
					datei_kopieren(graphdat_file, list_1);
				end;
				2:
				begin
					datei_kopieren(valuefile, values_2);
					datei_kopieren(range_wrkfilekop, dat_2);
					datei_kopieren(graphdat_file, list_2);
				end;
				3:
				begin
					datei_kopieren(valuefile, values_3);
					datei_kopieren(range_wrkfilekop, dat_3);
					datei_kopieren(graphdat_file, list_3);
				end;
				4:
				begin
					datei_kopieren(valuefile, values_4);
					datei_kopieren(range_wrkfilekop, dat_4);
					datei_kopieren(graphdat_file, list_4);
				end;
			end;
(*				 assignfile(datei,valuefile);
				 rewrite(Datei);
				 closefile(datei);

				 datei_loeschen(valuefile); {&SB117: ge‰ndert}*)

			assignfile(wertedatei, valuefile);
			rewrite(wertedatei, 6);
			closefile(wertedatei);

			for pz := 0 to ausgaben^.Count - 1 do for pz2 := 0 to tgedit(ausgaben^.items[pz]).liste^.Count - 1 do if pelement(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.typ = ed_graph then
				pgrafenfenster(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.First := True;

			case compiliert of
				id_start_original: mstart_original.Enabled := True;
				id_start_repro: mstart_reproduktion.Enabled := True;
				id_start_modell: mstart_modell.Enabled := True;
			end;
			bstart.Enabled := True;
			check_startbutton_down;
			//				 bpause.visible:=true;
			bpause.Enabled := True;
			bstop.Enabled := True;//entwicklungsmodus;
			beinzelschritt.Enabled := True;
			updatemenuitems(self);

			PostMessage(HKern, wm_KernStarten, 0,0);{&CK26l:HKern!}
		end
		else
		begin
			if adv then
			begin
				data_store := data_store - 1;
				if data_store = 0 then data_store := 4;
			end;
			sendmessage(hkern, wm_terminatekern, 0,0);
			hkern := 0;
			updatemenuitems(self);
			set_kern_inaktiv;
			Enabled := True;

			exit;
		end;
	end
	else
	begin
		draw[1] := False;{&SB129: neu}
		draw[2] := False;
		draw[3] := False;
		draw[4] := False;

(*IF entwicklungsmodus then ergebnis:=messagedlg({$ifdef fra}'Programme est prÍt au lancement.'
														 {$else}{$ifdef usa}'Program is now ready for start.'
														 {$else}'Programm ist nun startbereit.'{$endif}{$endif}
														 , mtinformation,[mbcancel,mbok],0) else *)ergebnis := id_ok;
		if (ergebnis = id_ok) and Check_Schieber{&CK34c:IF-Bedingung ergÑnzt} then
		begin
			{				 Set_Kern_aktiv;} {&CK5:neue Zeile}
			draw[0] := True;{der aktuelle Durchlauf wird immer gezeichnet}
(*				 assignfile(datei,valuefile);
				 rewrite(Datei);
				 closefile(datei);

				 datei_loeschen(valuefile); {&SB117: ge‰ndert}*)

			assignfile(wertedatei, valuefile);
			rewrite(wertedatei, 6);
			closefile(wertedatei);

			for pz := 0 to ausgaben^.Count - 1 do for pz2 := 0 to tgedit(ausgaben^.items[pz]).liste^.Count - 1 do if pelement(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.typ = ed_graph then
						pgrafenfenster(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.First := True;

			case compiliert of
				id_start_original:
				begin
					mstart_original.Enabled := True;
					sgeschwindigkeit.Enabled := False;
					lFaktor.Enabled := sgeschwindigkeit.Enabled;
					lgeschwindigkeit.Enabled := sgeschwindigkeit.Enabled;
				end;
				id_start_repro: mstart_reproduktion.Enabled := True;
				id_start_modell:
				begin
					mstart_modell.Enabled := True;
					sgeschwindigkeit.Enabled := False;
					lFaktor.Enabled := sgeschwindigkeit.Enabled;
					lgeschwindigkeit.Enabled := sgeschwindigkeit.Enabled;
				end;
			end;
			bstart.Enabled := True;
			check_startbutton_down;
			//				 bpause.visible:=true;
			bpause.Enabled := True;
			bstop.Enabled := True;//entwicklungsmodus;
			beinzelschritt.Enabled := True;
			updatemenuitems(self);

			PostMessage(HKern, wm_KernStarten, 0,0);{&CK26m:HKern!}
		end
		else

		begin{&SB65: ge‰ndert}
			sendmessage(hkern, wm_terminatekern, 0,0);
			hkern := 0;
			updatemenuitems(self);
			set_kern_inaktiv;
			Enabled := True;

			exit;
		end;
	end;
	{&SB67b: folgender Block wurde wieder von oben hierhier verschoben}
{%B6 Hier ist die richtige Stelle f¸r das ‹berschreiben des
		range_wrkfilekop-Files. ---- hoffentlich !!!}
	Enabled := True;
	datei_kopieren(range_wrkfile, range_wrkfilekop);
	{%B6}
	mehrfachgezeichnet := True;{&CK28a:neue Zeile}
	aendern_gr := True;
	for pz := 0 to ausgaben^.Count - 1 do callstart(tgedit(ausgaben^.items[pz]));
	aendern_gr := False;{&CK46b:neue Zeile}
	mehrfachgezeichnet := False;{&CK28b:neue Zeile}
	anz_aus := anzahl_ausgaben;
	projektstart_abfrage := False;{&SB65: ge‰ndert}
	updatemenuitems(self);
	Projektlauf := True;
	if WindowState = wsMinimized then
	begin
		bPause.Down := True;
		bPauseClick(Self);
	end;
	//	fpakrang.write_wrkfile;
end;

procedure Tpakmaform.endmeldung(var Msg: TMessage);
var
	pz: Integer;
	msg2: tmessage;
	Daten: TBereichsgrenzenDaten;
	sgGrenzen: TStringGrid;
	Zaehler: Integer;
	autoskaliert: Boolean;
begin
	StopTimer.Enabled := False;
	msg2.wparam := 1;
	Kern_MausSichtbar(msg2);
	msg2.WParam := 0;
	ablaufbutton_blinken(msg2);
	enable_startschieber(False);
	compiler_nicht_gefunden := True;
	sendmessage(HKern, wm_TerminateKern, 0, 0);{&CK26n:HKern!}

	hkern := 0;
	if msg.msg = wm_pakma_endmess then
	{&SB204: neu}
	begin
		set_kern_inaktiv;
	end;
	FreeDevices;

	if not closeall then for pz := 0 to ausgaben^.Count - 1 do
		begin
			aendern_gr := False;
			tgedit(ausgaben^.items[pz]).aendern := False;
			tgedit(ausgaben^.items[pz]).updatemenu(False);
			//	 tgedit(ausgaben^.items[pz]).nicht_paint:=false;
		end;
	gerade_geladen := False;
	read_errorfile;{&CK10d:neue Zeile}
	updatemenuitems(self);

	if CloseAll then exit;
	sgGrenzen := TStringGrid.Create(Self);
	read_datfile(nil, Daten, sgGrenzen);
	autoskaliert := false;
	for Zaehler := 1 to sgGrenzen.RowCount do	if Daten.AutoSkalierung[Zaehler] mod 128 <> 0 then
	begin
		autoskaliert := true;
		AutoSkaliere(Zaehler, Daten, sgGrenzen);
	end;
	if autoskaliert then SetzeBereichsgrenzen(nil, Daten, sgGrenzen);
	Projektlauf := False;
	{ projektstart_abfrage:=true;} {&SB65: ge‰ndert} {&SB66: wieder ausgeklammert}
end;

function Tpakmaform.anzahl_ausgaben: Integer;
var
	prg, Quellewrk: textfile;
	line: shortstring;
	ausdruck1,
  ausdruck: shortstring;
  anz, anz1,
  p: Integer;
begin{anzahl_ausgaben}
  anz := 0;
  assignfile(prg, editor_wrkfile);
  {$I-} reset(prg);{$I+}
  if ioresult = 0 then
  begin
    while not EOF(prg) do
    begin
			readln(prg, line);
			if POS(outmarker, line) > 0 then
			begin
				Ausdruck := convert_umlaute(COPY(line, POS(outmarker, line) + length(outmarker), Length(line)));
				{ Var1, Var2, ..., VarN); }
				p := Length(Ausdruck);
				while ((Ausdruck[p] <> ')') and (p > 0)) do DEC(p);
				Ausdruck := COPY(Ausdruck, 1,P);{ Var1, Var2, ..., VarN }
				if POS(',', Ausdruck) > 0 then repeat
						Ausdruck1 := COPY(Ausdruck, 1,POS(',', Ausdruck) - 1);
						{ Var1 }
						Ausdruck := COPY(Ausdruck, POS(',', Ausdruck) + 1,Length(Ausdruck));
						{ Var2, ..., VarN }
						inc(anz);
					until Pos(',', Ausdruck) = 0;
				ausdruck := COPY(Ausdruck, 1,POS(')', Ausdruck) - 1);
				inc(anz);
			end;
		end;
		closefile(prg);
	end;
	{%B5 ‹berpr¸fen, ob selbstdefinierte Variable vorhanden sind}
	anz1 := 0;
	assignfile(Quellewrk, range_wrkfilekop);
	{$I-} reset(Quellewrk);{$I+}
	if ioresult = 0 then
	begin
		readln(Quellewrk, line);
		while not EOF(Quellewrk) do
		begin
			readln(Quellewrk, line);
			Inc(anz1);
		end;
	end;
	closefile(Quellewrk);
	if anz1 > anz then anzahl_ausgaben := anz1
	else anzahl_ausgaben := anz;
	{%B5 Ende der énderung}
	{ anzahl_ausgaben := anz;}
end;{anzahl_ausgaben}

procedure Tpakmaform.GetMessung(var Msg: TMessage);
var
	AltValue: TVariable;{&CK42a:neue Variable}
	pz: Integer;
	function Equal(var Ziel, Quelle; Anzahl: Integer): Boolean;
	type
		Bytearray = array[1..10000] of Byte;
	var
		i: Integer;
	begin
		for i := 1 to Anzahl do if Bytearray(Ziel)[i] <> Bytearray(Quelle)[i] then
			begin
        Equal := False;
        Exit 
      end;
		Equal := True;
  end;
begin
  if anz_aus > Variable_MaxAnzahl then exit;{&CK38:neue Zeile}
  PAKGRAF.anz_aus := anz_aus;{&CK48}
  AltValue := Varvalue;{&CK42b:neue Zeile}
  WerteLesen;
  { Meldung an Unterfenster schicken, daﬂ Werte da sind }
	for pz := 0 to ausgaben^.Count - 1 do tgedit(ausgaben^.items[pz]).outgetmessung;

  if not Equal(Varvalue, AltValue, SizeOf(Varvalue)) then 
  begin{&CK42c:neue Bedingung fÅr Dateioperationen-Block}
    reset(wertedatei, 6);
    seek(wertedatei, filesize(wertedatei));
    blockwrite(wertedatei, varvalue, anz_aus + 1);
    closefile(wertedatei);
  end;
end;

procedure Tpakmaform.GetNeugraf(var Msg: TMessage);{&CK53b: neue Methode}
var 
  pz, pz2: Integer;
begin
	Varvalue[0] := id_neugraf;
	for pz := 0 to ausgaben^.Count - 1 do
	begin
		tgedit(ausgaben^.items[pz]).outgetmessung;
		for pz2 := 0 to tgedit(ausgaben^.items[pz]).liste.Count - 1 do if pelement(tgedit(ausgaben^.items[pz]).liste.items[pz2])^.typ = ed_graph then
				pgrafenfenster(tgedit(ausgaben^.items[pz]).liste.items[pz2])^.First := True;
	end;
	rewrite(wertedatei, 6);
	closefile(wertedatei);
	Varvalue[0] := 0;
end;

procedure Tpakmaform.ReadSchieber(var Msg: TMessage);{&CK32b:neue Methode}
type
	realparam = record
    case Integer of 
      0: (WParam: Word;
        LParam: Longint);
      1: (realWert: Real48);
  end;
var 
  wert: realparam;
  aktuell: PSchieber;
  pz: Longint;
begin
  Aktuell := PSchieber(TabSchieber[Msg.WParam].PtrSchieber);
  if Aktuell = NIL then Wert.realWert := 0 
  else with Aktuell^ do 
    begin
      Position := S_Schieber.position;
      if not Eigen.Horizontal then Position := Eigen.Teilung - Position;
      case eigen.Schiebertyp of
        id_Schieber: if Eigen.Linear then Wert.realWert := Eigen.Minwert + (Eigen.Maxwert - Eigen.Minwert) * Position / Eigen.Teilung
					else Wert.realWert := Eigen.Minwert * Exp(Ln(Eigen.Maxwert / Eigen.Minwert) * Position / Eigen.Teilung);
        id_Schalter: Wert.realWert := Position;
        id_Taster:
        begin
          Wert.realWert := Position;
          if Eigen.Grund_0 = Eigen.Horizontal then S_Schieber.position := 0
          else S_Schieber.position := 1;
          if s_schieber.position <> wert.realwert then for pz := 0 to ausgaben.Count - 1 do if tgedit(ausgaben.items[pz]).handle <> tgedit(s_schieber.parent).handle then
								sendmessage(tgedit(pakmaform.ausgaben.items[pz]).handle, pm_aktualisiere_schieber, pakmaform.getausgabennr(tgedit(s_schieber.parent).handle), 0);
          Paint_Akt_Schieber := NIL;
        end
      end;
    end;
  postmessage(HKern, wm_pakma_gschieber, Wert.Wparam, Wert.LParam);
end;

procedure Tpakmaform.GetCleargraf(var Msg: TMessage);{&CK27c: neue Methode}
var 
  pz: Integer;
  procedure check_fenster(p: tgedit);
  var 
    scr: hdc;
    pz2: Integer;
  begin
		scr := getdc(p.handle);
    for pz2 := 0 to p.liste^.Count - 1 do callgetmessung_cleargraf(scr, p, p.liste^.items[pz2]);
    releasedc(p.handle, scr);
  end;
begin
  for pz := 0 to ausgaben^.Count - 1 do check_fenster(tgedit(ausgaben^.items[pz]));
  rewrite(wertedatei, 6);
  closefile(wertedatei);
end;

procedure Tpakmaform.clear_errorfile;
var 
  dest: file;
begin
  assignfile(dest, fehlerfile);
  rewrite(dest);
  closefile(dest);
  erase(dest);
end;

procedure Tpakmaform.WerteLesen;
var 
  Groesse: Word;
  nHandle: THandle;
	Zeiger: Pointer;{&CK3a: geÑndert, frÅher : PVariable}
  VarNr: Integer;{&CK3b: neue Variable}
begin{WerteLesen}
  OpenClipboard(handle);
  nHandle := GetClipboardData(cf_pakma);
  Zeiger := Globallock(nHandle);
  {&CK3c:2 neue Zeilen statt alter Zuweisung ' Varvalue := Zeiger^ '}
  if zeiger <> NIL then
	begin
    Feld^.Zuweisung(Zeiger);
    for VarNr := 0 to Variable_MaxAnzahl do Varvalue[VarNr] := Feld^.Value(VarNr, 0);
  end;
  GlobalUnlock(nHandle);
  CloseClipboard;
  if Varvalue[0] = id_cleargraf then Varvalue[0] := id_statt_cleargraf{&CK27b: neue Zeile}
end;{WerteLesen}

procedure Tpakmaform.TimerTimer(Sender: TObject);
var 
  msg: tmessage;
begin
	startaufruf(msg);
end;

procedure Tpakmaform.mstart_originalClick(Sender: TObject);
var 
  _str: array[0..255] of Char;
  _hwnd: String[10];{&CK26b:neu}
  Mssg: TMsg;
  ExecRes, pz, pz2: Integer;
  graph_zuruecksetzen: Boolean;
  msg: tmessage;
  ergebnis: Boolean;
begin
	boriginal.down := True;
  Enabled := False;
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.hide;
  if bereichsgrenzen <> NIL then
  begin
    bereichsgrenzen.bOKClick(Self);
		repeat
      application.ProcessMessages;
		until bereichsgrenzen = NIL;
  end;
  if varwindow <> NIL then
  begin
		varwindow.bOKClick(Self);
    repeat
      application.ProcessMessages;
    until varwindow = NIL;
  end;
	if ewindow <> NIL then
	begin
		ewindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until ewindow = NIL;
	end;
	if exwindow <> NIL then
	begin
		exwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until exwindow = NIL;
	end;
	if hkern <> 0 then
	begin
		sendmessage(hkern, wm_fastterminatekern, 0,0);
		repeat
			application.ProcessMessages;
		until not ProjektLauf;
		updatemenuitems(self);
		set_kern_inaktiv;
	end;
	if hkern = 0 then
	begin
		berneutstarten.Enabled := False;
		mstart_original.Enabled := False;
		boriginal.Enabled := False;
		mstart_reproduktion.Enabled := False;
		breproduktion.Enabled := False;
		mstart_modell.Enabled := False;
		bmodell.Enabled := False;
		compiler_nicht_gefunden := False;
		{  projektstart_abfrage:=true;} {&SB64: neu} {&SB66: wieder ausgeklammert}

		if not check_restart(id_start_original, graph_zuruecksetzen) then
		{&SB13: neu}
		begin
			statusbar.panels[0].Text := 'Kernprogramm wird umgesetzt, Ablauf als Original - Bitte warten...';
			BeendeHilfe;
			SaveFiles;
			if not Check_files then Warnung(handle, wng_prg_nicht_kompl)
			else if Kern_Freigabe then
			begin
				if auto_call then mstartwerteclick(self);
				{clear_errorfile;}
				Check_Schiebernamen;{&CK33b:neue Zeile}

				if graph_zuruecksetzen then for pz := 0 to ausgaben^.Count - 1 do
					begin
						for pz2 := 0 to tgedit(ausgaben^.items[pz]).liste^.Count - 1 do if pelement(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.typ = ed_graph then
								pgrafenfenster(tgedit(ausgaben^.items[pz]).liste^.items[pz2])^.First := True;
						tgedit(ausgaben^.items[pz]).nicht_paint := False;
						tgedit(ausgaben^.items[pz]).repaint(msg);
					end;

(*				str(get16bithandle(handle),_hwnd);                     {&CK26c:neue Zeile}
				strpcopy(_str,compiler+ ' 0 1 '+_hwnd); {&CK26d:_hwnd!}*)

				Ablauf := 'Original';
				{VU 01}
				{   		EnableMenuItem(getMenu(handle), cm_restart, MF_enabled);} {&SB32: ausgeklammert}
(*				ExecRes:= WinExec(_str, sw_hide);
				IF ExecRes > 32 THEN*)
				was_erneut_starten := id_start_original;{&SB32: neu}
				if compiliert = id_nicht_compiliert then ergebnis := kern_starten(True)
				else ergebnis := True;
				if ergebnis then
				begin
					{  				WHILE GetModuleUsage(ExecRes) > 0 DO}
					begin
						compiliert := id_start_original;{&SB13: neu}

						(*          set_tgedit_paint(false); {&SB1: neu}*)

						if PeekMessage(Mssg, 0,0,0,pm_remove) then
						begin
							DispatchMessage(Mssg);
						end;
					end;
				end;
				Lock_Startaufruf := False;{&CK14}
				timer.Enabled := True;

				(*				set_tgedit_paint(false); {&SB1: neu}*)
			end;
			{%B6 auskommentiert}
{Erstellen einer Kopie des Bereichsgrenzenfiles
								ƒnderung 3.3.93 von H.Reichelt/C.Nieke }
			{datei_kopieren(range_wrkfile,range_wrkfilekop);  }
		end;

		if was_erneut_starten <> id_nicht_compiliert then merneutstarten.Enabled := True;
		if compiliert = id_nicht_compiliert then statusbar.panels[0].Text := '';
		//	if was_erneut_starten=id_start_original then boriginal.glyph.LoadFromResourceName(hinstance,'original_hell') else boriginal.glyph.LoadFromResourceName(hinstance,'original');
		//	breproduktion.glyph.LoadFromResourceName(hinstance,'repro');
		//	bmodell.glyph.LoadFromResourceName(hinstance,'modell');
		//	boriginal.down:=was_erneut_starten=id_start_original;
	end;
end;

procedure Tpakmaform.mErneutstartenClick(Sender: TObject);
begin
	if hkern <> 0 then
	begin
		sendmessage(hkern, wm_fastterminatekern, 0,0);
		repeat
      application.ProcessMessages;
    until not ProjektLauf;
    updatemenuitems(self);
    set_kern_inaktiv;
  end;
  if hkern = 0 then
  begin
		if boriginal.down then mstart_originalclick(self);
    if breproduktion.down then mstart_reproduktionclick(self);
    if bmodell.down then mstart_modellclick(self);
(*		case was_erneut_starten of
			id_start_original: mstart_originalclick(self);
			id_start_repro: mstart_reproduktionclick(self);
			id_start_modell: mstart_modellclick(self);
		end;*)
  end;
end;

procedure Tpakmaform.SaveFiles;
begin{SaveFiles}
	if varwindow <> NIL then varwindow.bOKClick(Self);
	if bereichsgrenzen <> NIL then bereichsgrenzen.bOKClick(Self);
	if ewindow <> NIL then
	begin
		ewindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until ewindow = NIL;
	end;
	if exwindow <> NIL then
	begin
		exwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until exwindow = NIL;
	end;
	setcurrentdir(PD);
end;{SaveFiles}

procedure Tpakmaform.bstartClick(Sender: TObject);
var 
  msg: tmessage;
  zaehler1, zaehler2: Longint;
begin
	if bstart.down then
  begin
		sendmessage(hkern, wm_startknopf, 1,0);
    msg.wparam := 0;
		ablaufbutton_blinken(msg);
		updatemenuitems(self);
		enable_startschieber(bstart.down);
  end
  else bstart.down := True;
end;

procedure Tpakmaform.beinzelschrittClick(Sender: TObject);
begin
	sendMessage(HKern, wm_kerneinzelschritt, 0,0);
  beinzelschritt.down := False;
	bpause.down := True;
end;

procedure Tpakmaform.bstopClick(Sender: TObject);
var msg: TMessage;
begin
	FortlaufendeAufnahme := False;
	bpause.down := False;
	bstop.down := False;
	StopTimer.Enabled := True;
	SendMessage(HKern, wm_fastterminatekern, 0,0);
	repeat
		application.ProcessMessages;
	until not ProjektLauf;
	updatemenuitems(self);
	hkern := 0;
end;

procedure Tpakmaform.bpauseClick(Sender: TObject);
begin
	sendMessage(HKern, wm_kernpause, 0,0);
end;

procedure Tpakmaform.sgeschwindigkeitChange(Sender: TObject);
var 
  faktor: Extended;
  faktor_string: String;
begin
  if hkern <> 0 then sendMessage(HKern, wm_kerngeschwindigkeit, sgeschwindigkeit.position, 0);
  faktor := exp((maximum(sgeschwindigkeit.Position, 1) / 10) * ln(10)) / 100;
  if faktor >= 100 then faktor_string := strr(faktor, 0)
  else if faktor >= 10 then faktor_string := strr(faktor, 1)
	else faktor_string := strr(faktor, 2);
  lgeschwindigkeit.Caption := faktor_string;
end;

procedure Tpakmaform.mNeueVariabledefinierenClick(Sender: TObject);
begin
  if bereichsgrenzen = NIL then mbereichsgrenzenclick(self);
  bereichsgrenzen.add_newvar;
end;

procedure Tpakmaform.mSelbstdefinierteVariableloeschenClick(Sender: TObject);
begin
	if bereichsgrenzen = NIL then mbereichsgrenzenclick(self);
	bereichsgrenzen.del_var;
end;

procedure Tpakmaform.mAusgabefensterOptionenClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).optionen_diag;
end;

procedure Tpakmaform.mHintergrundbildexportierenClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).hintergrundbild_exportieren;
end;

procedure Tpakmaform.mStempelnClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).stempeln_diag;
end;

procedure Tpakmaform.mdialogfuergraphikdatenablageClick(Sender: TObject);
begin
  zeige_dialog_graphdaten := not zeige_dialog_graphdaten;
  if zeige_dialog_graphdaten then
  begin
		mgraphendatenimmerzeichnen.Checked := True;
		mgraphendatenimmerzeichnen_runtime.Checked := True;
  end;
  mdialogfuergraphikdatenablage.Checked := zeige_dialog_graphdaten;
end;

procedure Tpakmaform.bspeichernClick(Sender: TObject);
begin
  mspeichernclick(self);
end;

procedure Tpakmaform.mEditierenClick(Sender: TObject);
var
  pz: Integer;
begin
	if not Entwicklungsmodus then Goto_EntwicklungsModus;
  if meditieren_gr.Enabled then meditieren_grclick(self);
  for pz := 0 to ausgaben^.Count - 1 do if not tgedit(ausgaben.items[pz]).aendern then
    begin
			tgedit(ausgaben^.items[pz]).nicht_paint := False;
      tgedit(ausgaben^.items[pz]).aendern_status;
      tgedit(ausgaben^.items[pz]).updatemenu(False);
		end;
  updatemenuitems(self);
end;

procedure Tpakmaform.mEditieren_grClick(Sender: TObject);
var
  pz: Integer;
begin
  glob_changed := True;
  Force_Update_Chart := False;
	aendern_gr := True;
	if gerade_geladen then for pz := 0 to ausgaben^.Count - 1 do tgedit(ausgaben^.items[pz]).ResetLoaded;
	gerade_geladen := False;
	for pz := 0 to ausgaben^.Count - 1 do
	begin
		tgedit(ausgaben^.items[pz]).nicht_paint := False;
		tgedit(ausgaben^.items[pz]).updatemenu(False){&SB110: ge‰ndert};
		tgedit(ausgaben^.items[pz]).ResetVideos;
		tgedit(ausgaben^.items[pz]).formpaint(self);
    tgedit(ausgaben^.items[pz]).getvariabdata;
  end;
  updatemenuitems(self);
end;

procedure tpakmaform.visedit_aktiv(var msg: tmessage);
var 
  althvisedit: Longint;
begin
  althvisedit := hvisedit;
  hvisedit := msg.wparam;
  if (msg.wparam <> 0) and (althvisedit <> msg.wparam) then sendmessage(msg.wparam, wm_pakma2visedit, handle, 0);
  if (hvisedit = 0) and not fileexists(pd + '\visedit.exe') then
  begin
    mviseditladen1.Enabled := False;
    mviseditladen2.Enabled := False;
    mviseditladen3.Enabled := False;
    mviseditladen4.Enabled := False;
    mexterneskernprg1.Enabled := False;
    mexterneskernprg2.Enabled := False;
    mexterneskernprg3.Enabled := False;
		mexterneskernprg4.Enabled := False;
  end
	else
  begin
    mviseditladen1.Enabled := True;
		mviseditladen2.Enabled := True;
    mviseditladen3.Enabled := True;
    mviseditladen4.Enabled := True;
    mexterneskernprg1.Enabled := True;
    mexterneskernprg2.Enabled := True;
    mexterneskernprg3.Enabled := True;
    mexterneskernprg4.Enabled := True;
  end;
  UpdateMenuItems(self);
end;

procedure Tpakmaform.mlschwarzClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_lschwarz;
end;

procedure Tpakmaform.mlweissClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_lweiss;
end;

procedure Tpakmaform.mlblauClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_lblau;
end;

procedure Tpakmaform.mlrotClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_lrot;
end;

procedure Tpakmaform.mlgruenClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_lgruen;
end;

procedure Tpakmaform.mlgelbClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_lgelb;
end;

procedure Tpakmaform.mltuerkisClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_ltuerkis;
end;

procedure Tpakmaform.mlviolettClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_lviolett;
end;

procedure Tpakmaform.mdkeineClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).dicke0;
end;

procedure Tpakmaform.mdduennClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).dicke1;
end;

procedure Tpakmaform.mdmittelClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).dicke2;
end;

procedure Tpakmaform.mddickClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).dicke3;
end;

procedure Tpakmaform.mdsehrdickClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).dicke4;
end;

procedure Tpakmaform.masolidClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).art_solid;
end;

procedure Tpakmaform.madashClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).art_dash;
end;

procedure Tpakmaform.madotClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).art_dot;
end;

procedure Tpakmaform.madashdotClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).art_dashdot;
end;

procedure Tpakmaform.madashdotdotClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).art_dashdotdot;
end;

procedure Tpakmaform.mftransparentClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_fkeine;
end;

procedure Tpakmaform.mfschwarzClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_fschwarz;
end;

procedure Tpakmaform.mfweissClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_fweiss;
end;

procedure Tpakmaform.mfblauClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_fblau;
end;

procedure Tpakmaform.mfrotClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_frot;
end;

procedure Tpakmaform.mfgruenClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_fgruen;
end;

procedure Tpakmaform.mfgelbClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_fgelb;
end;

procedure Tpakmaform.mftuerkisClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_ftuerkis;
end;

procedure Tpakmaform.mfviolettClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).col_fviolett;
end;

procedure Tpakmaform.mrelativClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).verbindung_relativ;
end;

procedure Tpakmaform.mfixiertClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).verbindung_fixiert;
end;

procedure Tpakmaform.mkonstanteFormClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).verbindung_mitbewegen;
end;

procedure Tpakmaform.mMasterpunktClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).verbindung_bezug;
end;

procedure Tpakmaform.mNachlaeuferClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).verbindung_referenz;
end;

procedure Tpakmaform.mBeziehungenzeigenClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).show_beziehungen;
end;

procedure Tpakmaform.mabsolutenNullpunktwaehlenClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).nullpunkt_setzen;
end;

procedure Tpakmaform.mNeuzeichnenClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).neu_zeichnen;
end;

procedure Tpakmaform.mAusschneiden2Click(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).ausschneiden;
end;

procedure Tpakmaform.mKopieren2Click(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).kopieren;
end;

procedure Tpakmaform.mEinfuegen2Click(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).einfuegen;
end;

procedure Tpakmaform.mLoeschenClick(Sender: TObject);
begin
	if mbearbeiten_editor.Visible then
	begin
		if ActiveMDIChild.ClassName = 'Tewindow' then ewindow.meditortext.clearselection;
		if ActiveMDIChild.ClassName = 'TeXwindow' then if exwindow.pcEditorText.ActivePage = exwindow.tsInit then exwindow.minittext.clearselection
		else exwindow.mausgabetext.clearselection;
	end;
end;

procedure Tpakmaform.mabsolutClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).verbindung_absolut;
end;

procedure tpakmaform.pakma_bestaetigung(var msg: tmessage);
var
  canclose: Boolean;
begin
	//	if msg.lparam=c_pakma_anfrage then if not netz then writeinistring('PAKMA.ini','Pakma aktiv','Antwort: '+stri(handle));
  canclose := False;
  formclosequery(self, canclose);
end;

procedure Tpakmaform.mw1Click(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.switchto_1;
end;

procedure Tpakmaform.mw2Click(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.switchto_2;
end;

procedure Tpakmaform.mw3Click(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.switchto_3;
end;

procedure Tpakmaform.mk1Click(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.copyto_1;
end;

procedure Tpakmaform.mk2Click(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.copyto_2;
end;

procedure Tpakmaform.mk3Click(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.copyto_3;
end;

procedure Tpakmaform.mt1Click(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.swapwith_1;
end;

procedure Tpakmaform.mt2Click(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.swapwith_2;
end;

procedure Tpakmaform.mt3Click(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.swapwith_3;
end;

procedure Tpakmaform.maktuellenDatensatzumbenClick(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.rename_set;
end;

procedure Tpakmaform.mwDatensatzladenClick(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.load;
end;

procedure Tpakmaform.mwaktuellenDatensatzClick(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.save;
end;

procedure Tpakmaform.mVariablenlistebereinigenClick(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.cleanup;
end;

procedure Tpakmaform.malleVariablenAutoskalierenClick(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.scale_all;
end;

procedure Tpakmaform.meinzelneVariablenAutoskalierenClick(Sender: TObject);
begin
  if bereichsgrenzen <> NIL then bereichsgrenzen.scale_single;
end;

procedure Tpakmaform.mProjektInfostartenClick(Sender: TObject);
var 
  verzeichnisp, namep, exep: array[0..255] of Char;
	i: Word;
	InfoFullFilename: shortstring;
  procedure info_laden(ndatei: shortstring);
	var
    ndateip: array[0..255] of Char;
  begin
    strpcopy(namep, getnamefromfile(ndatei));
    strpcopy(verzeichnisp, getdirfromfile(ndatei));
    if findexecutable(namep, verzeichnisp, exep) > 32 then if (FileExists(ndatei)) then
      begin
        StrPCopy(namep, strpas(exep) + ' ' + ndatei);
        i := winexec(namep, sw_show);
      end;
  end;
begin
  ladendialog.Title := 'Projekt-Info starten';
  ladendialog.filter := 'HTML-Informationsdatei (*.htm)|*.htm|Write-Informationsdatei (*.wri)|*.wri|Alle Dateien (*.*)|*.*';
  ladendialog.initialdir := lade_dir;
  ladendialog.filename := '*.htm';
  ladendialog.filterindex := 0;
  InfoFullFilename := StrPas(ProjektFullFilename);
  if infoFullFilename <> '' then
  begin
    i := pos('.', infofullfilename);
    if i <> 0 then infofullfilename := copy(infofullfilename, 1,i - 1);
    i := 0;
    info_laden(infofullfilename + '.htm');
    if i < 32 then info_laden(infofullfilename + '.wri');
    if i < 32 then if not (FileExists(InfoFullFilename + '.htm')) and not (FileExists(InfoFullFilename + '.wri')) then
			begin
        if ladendialog.Execute then
        begin
          infofullfilename := ladendialog.FileName;
          i := 0;
          info_laden(infofullfilename);
        end
        else i := 32;
      end;
    if i < 32 then
    begin
      infofullfilename := {$ifdef fra}'An error appeared loading the information file!'{$else}
        {$ifdef usa}'An error appeared loading the information file!'{$else}'Es ist ein Fehler beim Laden der Informationsdatei ' +
        'aufgetreten!'{$endif}{$endif};
			messagedlg(infofullfilename, mtError, [mbOK], 0);
    end;
  end;
end;

procedure Tpakmaform.mVideoclipstartenClick(Sender: TObject);
var 
  verzeichnisp, namep, exep: array[0..255] of Char;
  i: Word;
  InfoFullFilename: shortstring;
  procedure video_laden(ndatei: shortstring);
  var 
    ndateip: array[0..255] of Char;
  begin
		strpcopy(namep, getnamefromfile(ndatei));
    strpcopy(verzeichnisp, getdirfromfile(ndatei));
    if findexecutable(namep, verzeichnisp, exep) > 32 then if (FileExists(ndatei)) then
      begin
        StrPCopy(namep, strpas(exep) + ' ' + ndatei);
        i := winexec(namep, sw_show);
      end;
  end;
begin{Videoclip_starten}
  ladendialog.Title := 'Videoclip starten';
  ladendialog.filter := 'MOV-Video (*.mov)|*.mov|AVI-Video (*.avi)|*.avi|Alle Dateien (*.*)|*.*';
  ladendialog.initialdir := lade_dir;
  ladendialog.filename := '*.mov';
  ladendialog.filterindex := 0;
  InfoFullFilename := StrPas(ProjektFullFilename);
  if infoFullFilename <> '' then
  begin
    i := pos('.', infofullfilename);
    if i <> 0 then infofullfilename := copy(infofullfilename, 1,i - 1);
    i := 0;
    video_laden(infofullfilename + '.mov');
    if i < 32 then video_laden(infofullfilename + '.avi');
    if i < 32 then if not (FileExists(InfoFullFilename + '.mov')) and not (FileExists(InfoFullFilename + '.avi')) then
      begin
        if ladendialog.Execute then
        begin
          infofullfilename := ladendialog.FileName;
          i := 0;
					video_laden(infofullfilename);
				end
        else i := 32;
      end;
		if i < 32 then
    begin
      infofullfilename := {$ifdef fra}'An error appeared loading the video!'{$else}
        {$ifdef usa}'An error appeared loading the video!'{$else}'Es ist ein Fehler beim Laden des Videos ' +
        'aufgetreten!'{$endif}{$endif};
      messagedlg(infofullfilename, mtError, [mbOK], 0);
    end;
  end;
end;

procedure Tpakmaform.mVisEditladen1Click(Sender: TObject);
begin
  visedit_laden;
end;

procedure tpakmaform.visedit_laden;
var 
  buf, shortfilename: array[0..255] of Char;
  zaehler: Longint;
begin
(*	if hvisedit>0 then bringwindowtotop(Hvisedit)
	else
	begin
    zaehler:=0;
		repeat
			inc(zaehler);
      sendmessage(hwnd_broadcast,wm_pakma2visedit,0,0);
      sendmessage(hwnd_broadcast,wm_pakma2visedit,handle,0);
      application.processmessages;
		until (hvisedit<>0) or (zaehler=1000);
		if hvisedit>0 then bringwindowtotop(Hvisedit)
		else
		begin*)

  if (strlen(projektfullfilename) <> 0) then
  begin
    if projektoptionen.visedit then
    begin
      strpcopy(buf, td + '\' + getnamewithoutextfromfile(strpas(projektfullfilename)) + '.ved');
      getshortpathname(buf, shortfilename, 255);
			strpcopy(buf, pd + '\visedit.exe "' + strpas(shortfilename) + '"')
    end
    else if fileexists(copy(strpas(projektfullfilename), 1,strlen(projektfullfilename) - 3) + 'ved') then
		begin
      getshortpathname(projektfullfilename, shortfilename, 255);
      strpcopy(buf, pd + '\visedit.exe "' + copy(strpas(shortfilename), 1,strlen(shortfilename) - 3) + 'ved"')
    end
    else strpcopy(buf, pd + '\visedit.exe');
  end
  else strpcopy(buf, pd + '\visedit.exe');{&SB106: ge‰ndert}
  winexec(buf, sw_shownormal);
  repeat
		sendmessage(hwnd_broadcast, wm_pakma2visedit, 0,0);
    sendmessage(hwnd_broadcast, wm_pakma2visedit, handle, 0);
    application.ProcessMessages;
  until hvisedit <> 0;

(*    end;
	end;*)
end;

procedure Tpakmaform.mVisEditladen2Click(Sender: TObject);
begin
  visedit_laden;
end;

procedure Tpakmaform.mVisEditladen3Click(Sender: TObject);
begin
  visedit_laden;
end;

procedure Tpakmaform.mVisEditladen4Click(Sender: TObject);
begin
  visedit_laden;
end;

procedure Tpakmaform.mexterneskernprg1Click(Sender: TObject);
begin
  externes_kernprogramm;
end;

procedure Tpakmaform.mexterneskernprg2Click(Sender: TObject);
begin
	externes_kernprogramm;
end;

procedure Tpakmaform.mexterneskernprg3Click(Sender: TObject);
begin
  externes_kernprogramm;
end;

procedure Tpakmaform.mexterneskernprg4Click(Sender: TObject);
begin
  externes_kernprogramm;
end;

procedure Tpakmaform.mAusgabefensterReihenfolgeaendernClick(Sender: TObject);
var 
  fensterzaehler, pz: Byte;
  procedure Ausgaben_vertauschen(P: tgedit);
  var 
    KlassName: PChar;
  begin
    p.angeordnet := True;
    if p.rangfolge_nr = 0 then p.rangfolge_nr := 1
    else
    begin
      p.rangfolge_nr := 0;
			p.bringtofront;
    end;
  end;
begin
  fensterzaehler := ausgaben^.Count;
  for pz := 0 to fensterzaehler - 1 do tgedit(ausgaben^.items[pz]).angeordnet := False;
  if fensterzaehler > 1 then
  begin
    if fensterzaehler > 2 then
    begin
      if Messagedlg({$ifdef fra}'To change the order of the windows first activate the lowest, '{&SB55d: ge‰ndert} + ' then the others and last the upper one. Then Save.'
        {$else}{$ifdef usa}'To change the order of the windows first activate the lowest, ' + ' then the others and last the upper one. Then Save.'
        {$else}'Um die Reihenfolge der Fenster zu ‰ndern, zuerst das unterste, ' +
        'dann die dar¸berliegenden bis zum obersten aktivieren. Dann speichern.'{$endif}{$endif},
        mtInformation, [mbOK, mbCancel], 0) = id_ok then
      begin
        glob_changed := True;{&SB50c: neu}
        if activemdichild.ClassName = 'Tgedit' then
				begin
          fenster_reihenfolge_aendern := fensterzaehler - 1;
          tgedit(activemdichild).rangfolge_nr := fensterzaehler - 1;
					tgedit(activemdichild).angeordnet := True;
        end
        else
        begin
          fenster_reihenfolge_aendern := fensterzaehler;
        end;
      end;
		end
    else
    begin
      if Messagedlg({$ifdef fra}'The order of the windows has been swapped. Please save.'
        {$else}{$ifdef usa}'The order of the windows has been swapped. Please save.'
        {$else}'Die Reihenfolge der Fenster wurde vertauscht. Bitte speichern.'{$endif}{$endif},
        mtInformation, [mbOK, mbCancel], 0) = id_ok then
      begin
        glob_changed := True;{&SB50c: neu}
        for pz := 0 to fensterzaehler - 1 do ausgaben_vertauschen(tgedit(ausgaben^.items[pz]));
      end;
    end;
  end;
end;

procedure Tpakmaform.mAusgabefensterReihenfolgewiederherstellenClick(Sender: TObject);
var 
  fensterzaehler, rangfolge, pz: Byte;
begin
  fensterzaehler := ausgaben^.Count;
  if fensterzaehler > 1 then
  begin
    for rangfolge := fensterzaehler - 1 downto 0 do for pz := 0 to fensterzaehler - 1 do if tgedit(ausgaben^.items[pz]).rangfolge_nr = rangfolge then tgedit(ausgaben^.items[pz]).bringtofront;
    Messagedlg({$ifdef fra}'The selected order of the output windows has been restored.'
      {$else}{$ifdef usa}'The selected order of the output windows has been restored.'
      {$else}'Die eingestellte Reihenfolge der Ausgabefenster wurde wiederhergestellt.'{$endif}{$endif},
      mtInformation, [mbOK], 0);
  end;
end;

procedure Tpakmaform.autoimport_kern_vars(var msg: tmessage);{&SB77: neu}
begin
	SetForegroundWindow(Handle);
	showwindow(Handle, sw_restore);
	BringWindowToTop(Handle);
	SetFocus;
	externes_kernprogramm;
end;

procedure Tpakmaform.clear_valuefile;
var
  dest: file;
begin
  datei_loeschen(valuefile);{&SB117: ge‰ndert}
  assignfile(dest, valuefile);
  rewrite(dest);
  closefile(dest);
end;

procedure Tpakmaform.mInfoueberClick(Sender: TObject);
begin
  haupt_info.showmodal;
end;

procedure Tpakmaform.mHilfeverwendenClick(Sender: TObject);
begin
//	application.Helpcommand(help_helponhelp, 0);
	MessageDlg(
  {$ifdef usa} 'Unfortunately, at the moment there isn''t any help for ' {$else}'Leider ist momentan f¸r ' {$endif}
  + PAKMAName +
  {$ifdef usa} ' available'{$else}' noch keine aktuelle Hilfe verf¸gbar.'{$endif}, mtInformation, [mbOK], 0);
end;

procedure Tpakmaform.mindexClick(Sender: TObject);
begin
//  application.HelpCommand(help_finder, 0);
	MessageDlg(
    {$ifdef usa} 'Unfortunately, at the moment there isn''t any help for ' {$else}'Leider ist momentan f¸r ' {$endif}
  + PAKMAName +
  {$ifdef usa} ' available'{$else}' noch keine aktuelle Hilfe verf¸gbar.'{$endif}, mtInformation, [mbOK], 0);
end;

procedure tpakmaform.beendehilfe;
begin
//	application.HelpCommand(help_quit, 0);
end;

function copy_mdt(filename: PChar): Boolean;{&CK30a: aus TPakma.Load_Data ausgelagert}
const
  DefExt = 'mdt';
var 
  Source, dest: file;
  buf: array[1..1024] of Char;
  rd, wr: Integer;
begin
  assignfile(Source, strpas(check_extension(filename, 'mdt')));
  {$I-} reset(Source, 1);{$I+}
  if ioresult = 0 then
	begin
    assignfile(dest, Mesfile);
    rewrite(dest, 1);
		repeat
			blockread(Source, buf, 1024,rd);
      if (rd > 0) then blockwrite(dest, buf, rd, wr);
		until (rd = 0) or (rd <> wr);
    closefile(dest);
    closefile(Source);
    copy_mdt := True;
  end
  else copy_mdt := False;
end;

procedure Tpakmaform.mAusschneiden1Click(Sender: TObject);
begin
	if mbearbeiten_editor.Visible then
	begin
		if ActiveMDIChild.ClassName = 'Tewindow' then
		begin
			ewindow.meditortext.cuttoclipboard;
			ewindow.meditortextChange(self);
		end;
		if ActiveMDIChild.ClassName = 'TeXwindow' then
		begin
			if exwindow.pcEditorText.ActivePage = exwindow.tsInit then
			begin
				exwindow.minittext.cuttoclipboard;
				exwindow.minittextChange(self);
			end
			else
			begin
				exwindow.mausgabetext.cuttoclipboard;
				exwindow.mausgabetextChange(self);
			end;
		end;
	end;
end;

procedure Tpakmaform.mKopieren1Click(Sender: TObject);
begin
  if mbearbeiten_editor.Visible then
		begin
		if ActiveMDIChild.ClassName = 'Tewindow' then
		begin
			ewindow.meditortext.copytoclipboard;
			ewindow.meditortextChange(self);
		end;
		if ActiveMDIChild.ClassName = 'TeXwindow' then
		begin
			if exwindow.pcEditorText.ActivePage = exwindow.tsInit then
			begin
				exwindow.mInittext.copytoclipboard;
				exwindow.mInittextChange(self);
			end
			else
			begin
				exwindow.mAusgabetext.copytoclipboard;
				exwindow.mAusgabetextChange(self);
			end;
		end;
	end;
end;

procedure Tpakmaform.mEinfuegen1Click(Sender: TObject);
begin
	if mbearbeiten_editor.Visible then
	begin
		if ActiveMDIChild.ClassName = 'Tewindow' then ewindow.meditortext.pastefromclipboard;
		if ActiveMDIChild.ClassName = 'TeXwindow' then if exwindow.pcEditorText.ActivePage = exwindow.tsInit then exwindow.mInittext.pastefromclipboard
		else exwindow.mausgabetext.pastefromclipboard;
	end;
end;

procedure Tpakmaform.mAllesloeschenClick(Sender: TObject);
begin
	if mbearbeiten_editor.Visible then
	begin
		if ActiveMDIChild.ClassName = 'Tewindow' then
		begin
			ewindow.meditortext.SelectAll;
			ewindow.meditortext.clearselection;
		end;
		if ActiveMDIChild.ClassName = 'TeXwindow' then
		begin
			if exwindow.pcEditorText.ActivePage = exwindow.tsInit then
			begin
				exwindow.mInittext.SelectAll;
				exwindow.mInittext.clearselection;
			end
			else
			begin
				exwindow.mAusgabetext.SelectAll;
				exwindow.mAusgabetext.clearselection;
			end;
		end;
	end;
end;

procedure Tpakmaform.mskernprogrammClick(Sender: TObject);
var 
  ergebnis: Byte;
  projekt, laufwerk: shortstring;
  datei: file;
begin
	if cEvaluation then
	begin
		MessageDlg(
    {$ifdef usa} 'Saving the core program as module with '{$else}'Das Speichern des Kernprogramms als Modul ist mit '{$endif}
    + PAKMAName +
    {$ifdef usa} 'is not available.' {$else}' leider nicht mˆglich.' {$endif}
    , mtInformation, [mbOK], 0);
		exit;
	end;
	speicherndialog.title := {$ifdef usa}'Save core program'{$else}'Kernprogramm speichern unter'{$endif};
  speicherndialog.filter := {$ifdef usa}'PAKMA core program *.pkp)|*.pkp'{$else}'PAKMA Kernprogramm (*.pkp)|*.pkp'{$endif};
  speicherndialog.initialdir := lade_dir;
	projekt := strpas(projektfullfilename);
  if projekt = '' then speicherndialog.filename := '*.pkp'
  else
	begin
    if pos('.', projekt) = 0 then projekt := projekt + '.pkp'
    else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '.pkp';
    speicherndialog.filename := projekt;
  end;
  if speicherndialog.Execute then
  begin
    if pos('.', speicherndialog.FileName) = 0 then speicherndialog.FileName := speicherndialog.FileName + '.pkp';
    laufwerk := speicherndialog.filename;{&SB33: neu}
    if laufwerk[1] in ['A'..'Z'] then
    begin
      ergebnis := speichere_editor(td + '\editor.tmp', False);
			if fileexists(td + '\editor.tmp') then
      begin
        if datei_kopieren(td + '\editor.tmp', laufwerk) <> mrOk then
        begin
          messagedlg('Das Kernprogramm kann nicht gespeichert werden, weil nicht gen¸gend Platz vorhanden oder der Datentr‰ger nicht beschreibbar ist!', mtError, [mbOK], 0);
          mskernprogrammclick(self);
          exit;
        end;
        datei_loeschen(td + '\editor.tmp');
      end;
    end
		else ergebnis := speichere_editor(speicherndialog.FileName, False);
		if ergebnis <> id_ok then mskernprogrammclick(self);
	end;
end;

procedure Tpakmaform.mlKernprogrammClick(Sender: TObject);
var 
  ergebnis: Byte;
	laufwerk: shortstring;
  datei: file;
  buf: array[0..255] of Char;
begin
	ladendialog.title := 'Kernprogramm laden';
	ladendialog.filter := 'PAKMA Kernprogramm (*.pkp)|*.pkp|Alle Dateien (*.*)|*.*';
	ladendialog.initialdir := lade_dir;
	ladendialog.filename := '*.pkp';
	ladendialog.filterindex := 0;
	if ladendialog.Execute then
	begin
		if get_projektdateiversion(ladendialog.FileName) < 2.5 then
		{&SB7: Unterscheidung der Dateiversion}
		begin
			messagedlg('Die Datei "' + ladendialog.FileName + '" ist kein g¸ltiges ' + PAKMAName + '-Kernprogramm.', mtError, [mbOK], 0);
			mlkernprogrammclick(self);
		end
		else
    begin
			laufwerk := ladendialog.FileName;{&SB33: neu}
      if laufwerk[1] in ['A'..'Z'] then
      begin
				datei_kopieren(laufwerk, td + '\editor.tmp');
        strpcopy(buf, td + '\editor.tmp');
        setfileattributes(buf, faarchive);
        if fileexists(td + '\editor.tmp') then
        begin
          ergebnis := lade_editor(td + '\editor.tmp');
					datei_loeschen(td + '\editor.tmp');
				end
        else ergebnis := id_datei_nicht_gefunden;
      end
      else ergebnis := lade_editor(ladendialog.FileName);
    end;
    if ergebnis = id_ok then
    begin
      FPakrang.check_prgfile;{&CK2:neue Zeile}
			FPakrang.Write_wrkfile;{&CK2:neue Zeile}
      Pakglob.Create_incfiles;{&CK2:neue Zeile}
      VarlistFeld^.Rekonfigurieren;{&CK2:neue Zeile}
			if ewindow <> NIL then ewindow.formactivate(self);
		end;
  end;
end;

procedure Tpakmaform.msBereichsgrenzenClick(Sender: TObject);
var 
  ergebnis: Byte;
  projekt, laufwerk: shortstring;
  datei: file;
begin
	if cEvaluation then
	begin
		MessageDlg(
    {$ifdef usa}'Save scope limits as module with ' {$else}'Das Speichern der Bereichsgrenzen als Modul ist mit ' {$endif}
    + PAKMAName +
    {$ifdef usa} 'is unavailable.'{$else}' leider nicht mˆglich.'{$endif}
    , mtInformation, [mbOK], 0);
		exit;
	end;
	speicherndialog.title := {$ifdef usa}'Save scope limits as' {$else}'Bereichsgrenzen speichern unter'{$endif};
  speicherndialog.filter := {$ifdef usa} 'PAKMA scope limits (*.dat)|*.dat' {$else}'PAKMA Bereichsgrenzen (*.dat)|*.dat'{$endif};
	speicherndialog.initialdir := lade_dir;
  projekt := strpas(projektfullfilename);
  if projekt = '' then speicherndialog.filename := '*.dat'
  else
  begin
    if pos('.', projekt) = 0 then projekt := projekt + '.dat'
    else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '.dat';
    speicherndialog.filename := projekt;
  end;
  if speicherndialog.Execute then
  begin
    if pos('.', speicherndialog.FileName) = 0 then speicherndialog.FileName := speicherndialog.FileName + '.dat';
		laufwerk := speicherndialog.filename;{&SB33: neu}
    if laufwerk[1] in ['A'..'Z'] then
    begin
      ergebnis := speichere_range(td + '\range.tmp', False);
      if fileexists(td + '\range.tmp') then
      begin
        if datei_kopieren(td + '\range.tmp', laufwerk) <> mrOk then
        begin
					messagedlg(
          {$ifdef usa}'The scope limits can''t be saved, because the disc is full or write protected!' {$else}
          'Die Bereichsgrenzen kˆnnen nicht gespeichert werden, weil nicht gen¸gend Platz vorhanden oder der Datentr‰ger nicht beschreibbar ist!'
          {$endif}
          , mtError, [mbOK], 0);
          msbereichsgrenzenclick(self);
          exit;
				end;
				datei_loeschen(td + '\range.tmp');
      end;
    end
    else ergebnis := speichere_range(speicherndialog.FileName, False);
    if ergebnis <> id_ok then msbereichsgrenzenclick(self);
  end;
end;

procedure Tpakmaform.mlBereichsgrenzenClick(Sender: TObject);
var
  ergebnis: Byte;
  laufwerk: shortstring;
	datei: file;
  buf: array[0..255] of Char;
begin
  ladendialog.title := 'Load scope limits';
  ladendialog.filter := 'PAKMA scope limits (*.dat)|*.dat|All file (*.*)|*.*';
  ladendialog.initialdir := lade_dir;
  ladendialog.filename := '*.dat';
  ladendialog.filterindex := 0;
  if ladendialog.Execute then
  begin
    if get_projektdateiversion(ladendialog.FileName) < 2.5 then
    {&SB7: Unterscheidung der Dateiversion}
		begin
      messagedlg(
      {$ifdef usa}'The file "'{$else}'Die Datei "' {$endif}+ ladendialog.FileName +
      {$ifdef usa}'" contains no valid '{$else}'" enth‰lt keine g¸ltigen '{$endif}
      + PAKMAName +
      {$ifdef usa} ' scope limits.'{$else}'-Bereichsgrenzen.'{$endif}, mtError, [mbOK], 0);
      mlbereichsgrenzenclick(self);
    end
    else
    begin
      laufwerk := ladendialog.FileName;{&SB33: neu}
      if laufwerk[1] in ['A'..'Z'] then
      begin
        datei_kopieren(laufwerk, td + '\range.tmp');
        strpcopy(buf, td + '\range.tmp');
        setfileattributes(buf, faarchive);
				if fileexists(td + '\range.tmp') then
        begin
          ergebnis := lade_range(td + '\range.tmp');
          datei_loeschen(td + '\range.tmp');
        end
        else ergebnis := id_datei_nicht_gefunden;
      end
      else ergebnis := lade_range(ladendialog.FileName);
    end;
    if ergebnis = id_ok then
    begin
      if bereichsgrenzen <> NIL then bereichsgrenzen.formactivate(self);
		end;
	end;
end;

procedure Tpakmaform.msAktivesAusgabefensterClick(Sender: TObject);
var 
  ergebnis: Byte;
  projekt, laufwerk: shortstring;
  datei: file;
begin
	if cEvaluation then
	begin
		MessageDlg(
    {$ifdef usa} 'Saving output window with '{$else} 'Das Speichern von Ausgabefenstern als Modul ist mit ' {$endif}
    + PAKMAName +
    ' leider nicht mˆglich.', mtInformation, [mbOK], 0);
		exit;
	end;
	speicherndialog.title := {$ifdef usa}'Save active output window' {$else}'Aktives Ausgabefenster speichern unter'{$endif};
	speicherndialog.filter := {$ifdef usa}'PAKMA output window (*.out)|*.out'{$else}'PAKMA Ausgabefenster (*.out)|*.out'{$endif};
	speicherndialog.initialdir := lade_dir;
  projekt := strpas(projektfullfilename);
  if projekt = '' then speicherndialog.filename := tgedit(ausgaben.items[topausgabe]).titel + '.out'
  else
  begin
    if pos('.', projekt) = 0 then projekt := projekt + '_' + tgedit(ausgaben.items[topausgabe]).titel + '.out'
    else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '_' + tgedit(ausgaben.items[topausgabe]).titel + '.out';
    speicherndialog.filename := projekt;
  end;
  if topausgabe = -1 then Messagedlg({$ifdef fra}'FenËtre d''affichage non active.'
      {$else}{$ifdef usa}'No output window active.'
      {$else}'Kein Ausgabefenster aktiv.'{$endif}{$endif}, mtInformation, [mbOK], 0)
	else if speicherndialog.Execute then
  begin
    if pos('.', speicherndialog.FileName) = 0 then speicherndialog.FileName := speicherndialog.FileName + '.out';
		laufwerk := speicherndialog.filename;{&SB33: neu}
    if laufwerk[1] in ['A'..'Z'] then
    begin
      ergebnis := speichere_ausgabefenster(td + '\ausgabe.tmp', tgedit(ausgaben^.items[topausgabe]), False);
      if fileexists(td + '\ausgabe.tmp') then
      begin
        if datei_kopieren(td + '\ausgabe.tmp', laufwerk) <> mrOk then
        begin
          messagedlg(
          {$ifdef usa}
          'The output window can''t be saved, because the disc is full or invalid!'
          {$else}
          'Das Ausgabefenster kann nicht gespeichert werden, weil nicht gen¸gend Platz vorhanden oder der Datentr‰ger nicht beschreibbar ist!'
          {$endif}
          , mtError, [mbOK], 0);
					msaktivesausgabefensterclick(self);
          exit;
        end;
				datei_loeschen(td + {$ifdef usa}'\output.tmp'{$else}'\ausgabe.tmp'{$endif});
      end;
    end
    else ergebnis := speichere_ausgabefenster(speicherndialog.FileName, tgedit(ausgaben^.items[topausgabe]), False);
    if ergebnis <> id_ok then msaktivesausgabefensterclick(self);
	end;
end;

procedure Tpakmaform.mlAusgabefensterClick(Sender: TObject);
var
  ergebnis: Byte;
  laufwerk: shortstring;
  datei: file;
  fenster: tgedit;
  zaehler1, zaehler2, zaehler3, existsnr: Longint;
  exists: Boolean;
	buf: array[0..255] of Char;
begin{EditorLaden}
  ladendialog.title := 'Ausgabefenster laden';
  ladendialog.filter := 'PAKMA Ausgabefenster (*.out)|*.out|Alle Dateien (*.*)|*.*';
  ladendialog.initialdir := lade_dir;
	ladendialog.filename := '*.out';
  ladendialog.filterindex := 0;
  if ladendialog.Execute then
  begin
    if get_projektdateiversion(ladendialog.FileName) < 2.5 then
    {&SB7: Unterscheidung der Dateiversion}
		begin
			messagedlg('Die Datei "' + ladendialog.FileName + '" ist kein g¸ltiges ' + PAKMAName + '-Ausgabefenster.', mtError, [mbOK], 0);
      mlbereichsgrenzenclick(self);
    end
    else
		begin
			paksave.lade_verzeichnis := ladendialog.FileName;
			laufwerk := ladendialog.FileName;{&SB33: neu}
			if laufwerk[1] in ['A'..'Z'] then
			begin
				datei_kopieren(laufwerk, td + '\ausgabe.tmp');
				strpcopy(buf, td + '\ausgabe.tmp');
				setfileattributes(buf, faarchive);
				if fileexists(td + '\ausgabe.tmp') then
				begin
					ergebnis := lade_ausgabefenster(td + '\ausgabe.tmp', fenster);
					datei_loeschen(td + '\ausgabe.tmp');
				end
				else ergebnis := id_datei_nicht_gefunden;
			end
			else ergebnis := lade_ausgabefenster(ladendialog.FileName, fenster);
		end;
		if ergebnis = id_ok then
		begin
      for zaehler3 := 0 to fenster.liste.Count - 1 do
			begin
        exists := False;
        for zaehler1 := 0 to pakmaform.ausgaben.Count - 1 do for zaehler2 := 0 to tgedit(pakmaform.ausgaben.items[zaehler1]).liste.Count - 1 do
            if (pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]).Name = pelement(fenster.liste.items[zaehler3]).Name) and
              (pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]) <> pelement(fenster.liste.items[zaehler3])) then exists := True;
        if exists then
				begin
          existsnr := 1;
          repeat
            inc(existsnr);
            exists := False;
            for zaehler1 := 0 to pakmaform.ausgaben.Count - 1 do for zaehler2 := 0 to tgedit(pakmaform.ausgaben.items[zaehler1]).liste.Count - 1 do
                if (pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]).Name = pelement(fenster.liste.items[zaehler3]).Name + '_' + stri(existsnr)) and
                  (pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]) <> pelement(fenster.liste.items[zaehler3])) then exists := True;
          until not exists;
          pelement(fenster.liste.items[zaehler3]).Name := pelement(fenster.liste.items[zaehler3]).Name + '_' + stri(existsnr);
        end;
      end;
			if fenster.zwischenspeichern <> global_zwischenspeichern then
      {&SB1: neu}
      begin
				fenster.zwischenspeichern := global_zwischenspeichern;
        if not global_zwischenspeichern then
        begin
          fenster.loesche_zwischenspeicherbild(fenster.animations_canvas, False);
          fenster.zeichne_zwischenspeicher(fenster.canvas, fenster.animations_canvas);
        end;
      end;
      fenster.oldwidth := 0;
      fenster.oldheight := 0;
			fenster.FormResize(self);
      fenster.nicht_paint := False;{&SB63a: neu}
      fenster.loesche_zwischenspeicherbild(fenster.hintergrund_canvas, True);
      fenster.neu_zeichnen;{&SB63a: neu}
      Ebenenform.Update;
    end;
  end;
end;

procedure Tpakmaform.msMessdatenClick(Sender: TObject);
var
  ergebnis: Byte;
	projekt, laufwerk: shortstring;
	datei: file;
begin
  speicherndialog.title := 'Meﬂdaten speichern unter';
  speicherndialog.filter := 'PAKMA Meﬂdaten (*.mdt)|*.mdt';
  speicherndialog.initialdir := lade_dir;
  projekt := strpas(projektfullfilename);
	if projekt = '' then speicherndialog.filename := '*.mdt'
  else
  begin
    if pos('.', projekt) = 0 then projekt := projekt + '.mdt'
    else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '.mdt';
		speicherndialog.filename := projekt;
  end;
  if speicherndialog.Execute then
  begin
    if pos('.', speicherndialog.FileName) = 0 then speicherndialog.FileName := speicherndialog.FileName + '.mdt';
    laufwerk := speicherndialog.filename;{&SB33: neu}
    if laufwerk[1] in ['A'..'Z'] then
    begin
      ergebnis := speichere_messdaten(td + '\messdat.tmp', False);
      if fileexists(td + '\messdat.tmp') then
      begin
        if datei_kopieren(td + '\messdat.tmp', laufwerk) <> mrOk then
				begin
          messagedlg('Die Meﬂdaten kˆnnen nicht gespeichert werden, weil nicht gen¸gend Platz vorhanden oder der Datentr‰ger nicht beschreibbar ist!', mtError, [mbOK], 0);
					msmessdatenclick(self);
          exit;
        end;
        datei_loeschen(td + '\messdat.tmp');
      end;
    end
    else ergebnis := speichere_messdaten(speicherndialog.FileName, False);
    if ergebnis <> id_ok then msmessdatenclick(self);
  end;
end;

procedure Tpakmaform.mlMessdatenClick(Sender: TObject);
var
  ergebnis: Byte;
  laufwerk: shortstring;
	datei: file;
  buf: array[0..255] of Char;
begin
	ladendialog.title := 'Meﬂdaten laden';
  ladendialog.filter := 'PAKMA Meﬂdaten (*.mdt)|*.mdt|Alle Dateien (*.*)|*.*';
  ladendialog.initialdir := lade_dir;
  ladendialog.filename := '*.mdt';
	ladendialog.filterindex := 0;
  if ladendialog.Execute then
  begin
    if get_projektdateiversion(ladendialog.FileName) < 2.5 then
    {&SB7: Unterscheidung der Dateiversion}
		begin
			messagedlg('Die Datei "' + ladendialog.FileName + '" enth‰lt keine g¸ltigen ' + PAKMAName + '-Meﬂdaten.', mtError, [mbOK], 0);
      mlbereichsgrenzenclick(self);
    end
    else
    begin
      laufwerk := ladendialog.FileName;{&SB33: neu}
			if laufwerk[1] in ['A'..'Z'] then
      begin
        datei_kopieren(laufwerk, td + '\messdat.tmp');
				strpcopy(buf, td + '\messdat.tmp');
        setfileattributes(buf, faarchive);
        if fileexists(td + '\messdat.tmp') then
        begin
          ergebnis := lade_messdaten(td + '\messdat.tmp');
          datei_loeschen(td + '\messdat.tmp');
        end
        else ergebnis := id_datei_nicht_gefunden;
      end
			else ergebnis := lade_messdaten(ladendialog.FileName);
    end;
  end;
end;

procedure Tpakmaform.msMessdatenexportierenClick(Sender: TObject);
const
  bufsize = 1024;
  lasttyp = 5;
  anzkanal = 16;
  maxanz = 100000;
type 
	wordarray = array[1..maxanz div 2] of Word;
  longarray = array[1..maxanz div 4] of Longint;
var
	ergebnis: Byte;
  projekt, laufwerk: shortstring;
  datei: file;
  Source: file;
	dest: textfile;
  buf: array[1..bufsize] of Char;
  rd, wr: Integer;
  save: Boolean;
  maxmesw: array[1..10] of Word;
	anzfeld: array[1..lasttyp] of Word;
  maxfeld: Longint;
  anztyp: Word;
  f_w: array[1..anzkanal] of ^wordarray;
  f_l: array[1..anzkanal] of ^longarray;
	function speichere_sid(dateiname: shortstring; ueberschreiben: Boolean): Byte;
	var
		speichern: Byte;
		i, j, k: Longint;
	begin
		speichern := datei_speicherbar(dateiname, ueberschreiben);
		if speichern = id_ok then
		begin
			assignfile(dest, dateiname);
			rewrite(dest);
			assignfile(Source, Mesfile);
			reset(Source, 1);
			Write(dest, '%%identifier,sid', #13, #10);
			Write(dest, '%%title,', speicherndialog.FileName, #13, #10);
			Write(dest, '%%filedescription,erzeugt von PAKMA', #13, #10);
			i := 0;
			for i := 1 to anzkanal do
			begin
				new(f_w[i]);
				f_l[i] := pointer(f_w[i]);
				fillchar(f_w[i]^, sizeof(wordarray), 0);
			end;
			blockread(Source, maxmesw, 2 * lasttyp);
			maxfeld := 0;
			anztyp := 0;
			for i := 1 to lasttyp do
			begin
				blockread(Source, anzfeld[i], 2);
				if anzfeld[i] = 1 then anzfeld[i] := 8;
				if anzfeld[i] > 0 then
				begin
					for j := 1 to anzfeld[i] do blockread(Source, f_w[1]^, maxmesw[i]);
					inc(anztyp);
				end;
				if anzfeld[i] > maxfeld then maxfeld := anzfeld[i];
			end;
			Write(dest, '%%datasize,', maxfeld, ',', anztyp * maxmesw[1], #13, #10);
			if anzfeld[1] > 0 then Write(dest, '%%comment, Zaehldaten vorhanden', #13, #10);
			if anzfeld[2] > 0 then Write(dest, '%%comment, U_meter-Daten vorhanden', #13, #10);
			if anzfeld[3] > 0 then Write(dest, '%%comment, Maus-Daten vorhanden', #13, #10);
			if anzfeld[4] > 0 then Write(dest, '%%comment, Bit-Aus-Daten vorhanden', #13, #10);
			if anzfeld[5] > 0 then Write(dest, '%%comment, Bit-Ein-daten vorhanden', #13, #10);
			closefile(Source);
			reset(Source, 1);
			blockread(Source, maxmesw, 2 * lasttyp);
			for i := 1 to lasttyp do
			begin
				blockread(Source, j, 2);
				if anzfeld[i] > 0 then
				begin
					for j := 1 to anzfeld[i] do blockread(Source, f_w[j]^, maxmesw[i]);
					for j := 1 to maxmesw[1] div 2 do
					begin
						for k := 1 to maxfeld do
						begin
							if i = 2 then Write(dest, f_l[k]^[j])
							else Write(dest, f_w[k]^[j]);
							if k < maxfeld then Write(dest, ',')
							else Write(dest, #13, #10);
						end{for k};
					end{for j};
				end{if anzfeld};
			end{for i};
			closefile(Source);
			for i := 1 to anzkanal do dispose(f_w[i]);
			closefile(dest);
			speichere_sid := id_ok;
		end
		else speichere_sid := speichern;
	end;
begin
	speicherndialog.title := 'Meﬂdaten exportieren';
	speicherndialog.filter := 'Meﬂdaten CSV-Format (*.csv)|*.csv';
	speicherndialog.initialdir := lade_dir;
	projekt := strpas(projektfullfilename);
	if projekt = '' then speicherndialog.filename := '*.csv'
	else
	begin
		if pos('.', projekt) = 0 then projekt := projekt + '.csv'
		else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '.csv';
		speicherndialog.filename := projekt;
	end;
	if speicherndialog.Execute then
	begin
		if pos('.', speicherndialog.FileName) = 0 then speicherndialog.FileName := speicherndialog.FileName + '.csv';
		laufwerk := speicherndialog.filename;{&SB33: neu}
		if laufwerk[1] in ['A'..'Z'] then
		begin
			ergebnis := speichere_sid(td + '\csv.tmp', False);
			if fileexists(td + '\csv.tmp') then
			begin
				if datei_kopieren(td + '\csv.tmp', laufwerk) <> mrOk then
				begin
					messagedlg('Die Meﬂdaten (CSV-Format) kˆnnen nicht gespeichert werden, weil nicht gen¸gend Platz vorhanden oder der Datentr‰ger nicht beschreibbar ist!', mtError, [mbOK], 0);
					msmessdatenexportierenclick(self);
					exit;
				end;
				datei_loeschen(td + '\csv.tmp');
			end;
		end
		else ergebnis := speichere_sid(speicherndialog.FileName, False);
		if ergebnis <> id_ok then msmessdatenexportierenclick(self);
	end;
end;

procedure Tpakmaform.mlAlteMessdatenaktivierenClick(Sender: TObject);
var
	ergebnis: Word;
begin
  if not fileexists(td + '\mestmp.alt') then Messagedlg({$ifdef fra}'There is no old Data available.'
      {$else}{$ifdef usa}'There is no old Data available.'
      {$else}'Es sind keine alten Meﬂdaten verf¸gbar.'{$endif}{$endif},
			mtInformation, [mbOK], 0)
  else
	begin
		if fileexists(mesfile) then ergebnis := Messagedlg({$ifdef fra}'Do you really want to replace the current Data by the old one?'
        {$else}{$ifdef usa}'Do you really want to replace the current Data by the old one?'
        {$else}'Wollen Sie die aktuellen Meﬂdaten wirklich durch die alten ersetzen?'{$endif}{$endif},
        mtConfirmation, [mbYes, mbNo], 0)
    else ergebnis := id_yes;
    if ergebnis = id_yes then
    begin
      datei_kopieren(td + '\mestmp.alt', mesfile);
      messagedlg('Die alten Meﬂdaten wurden erfolgreich geladen.', mtInformation, [mbOK], 0);
    end;
  end;
end;

procedure Tpakmaform.mlAltesKernprogrammaktivierenClick(Sender: TObject);
var 
	ergebnis: Word;
begin
  if not fileexists(td + '\kern.alt') then Messagedlg({$ifdef fra}'There is no old Core available.'
      {$else}{$ifdef usa}'There is no old Core available.'
      {$else}'Es ist kein altes Kernprogramm verf¸gbar.'{$endif}{$endif},
      mtInformation, [mbOK], 0)
  else
  begin
		if fileexists(kernprogramm_editorfile) then ergebnis := Messagedlg({$ifdef fra}'Do you really want to replace the current Core by the old one?'
				{$else}{$ifdef usa}'Do you really want to replace the current Core by the old one?'
        {$else}'Wollen Sie das aktuelle Kernprogramm wirklich durch das alte ersetzen?'{$endif}{$endif},
        mtConfirmation, [mbYes, mbNo], 0)
    else ergebnis := id_yes;
    if ergebnis = id_yes then
    begin
      lade_editor(td + '\kern.alt');
      fPakrang.check_prgfile;
			fPakrang.Write_wrkfile;
      Pakglob.Create_incfiles;
      VarlistFeld^.Rekonfigurieren;
			if ewindow <> NIL then ewindow.FormActivate(self);
		end;
  end;
end;

procedure Tpakmaform.msprachewaehlenClick(Sender: TObject);
begin
//  sprachwahl.showmodal;
end;

procedure Tpakmaform.mSuchennachClick(Sender: TObject);
begin
	if mbearbeiten_editor.Visible then
	begin
		if ActiveMDIChild.ClassName = 'Tewindow' then ewindow.showfinddialog;
		if ActiveMDIChild.ClassName = 'TeXwindow' then exwindow.showfinddialog;
	end;
end;

procedure Tpakmaform.mErsetzenClick(Sender: TObject);
begin
	if mbearbeiten_editor.Visible then
	begin
		if ActiveMDIChild.ClassName = 'Tewindow' then ewindow.showreplacedialog;
		if ActiveMDIChild.ClassName = 'TeXwindow' then exwindow.showreplacedialog;
	end;
end;

procedure Tpakmaform.mWeitersuchenClick(Sender: TObject);
begin
	if mbearbeiten_editor.Visible then
	begin
		if ActiveMDIChild.ClassName = 'Tewindow' then ewindow.findnext;
		if ActiveMDIChild.ClassName = 'TeXwindow' then exwindow.findnext;
	end;
end;

procedure Tpakmaform.mallesauswaehlenClick(Sender: TObject);
begin
	if mbearbeiten_editor.Visible then
	begin
		if ActiveMDIChild.ClassName = 'Tewindow' then ewindow.meditortext.selectall;
		if ActiveMDIChild.ClassName = 'TeXwindow' then if exwindow.pcEditorText.ActivePage = exwindow.tsInit then exwindow.mInittext.selectall
		else exwindow.mAusgabetext.selectall;
	end;
end;

procedure Tpakmaform.mbezugsgraphbalkenxyClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).verbindung_graphxy;
end;

procedure Tpakmaform.mbezugsgraphbalkenxClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).verbindung_graphx;
end;

procedure Tpakmaform.mbezugsgraphbalkenyClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).verbindung_graphy;
end;

procedure Tpakmaform.mlanderefarbeClick(Sender: TObject);
begin
  if topausgabe <> -1 then with tgedit(ausgaben.items[topausgabe]) do
    begin
      farbdialog.color := linienfarbe;
			farbdialog.Caption := 'Linienfarbe ausw‰hlen';
      if farbdialog.showmodal = mrOk then
			begin
        linienfarbe := farbdialog.color;
        updatemenu(True);
        redraw(True);
			end;
    end;
end;

procedure Tpakmaform.mfanderefarbeClick(Sender: TObject);
begin
	if topausgabe <> -1 then with tgedit(ausgaben.items[topausgabe]) do
    begin
      farbdialog.color := fuellfarbe;
      farbdialog.Caption := 'F¸llfarbe ausw‰hlen';
			if farbdialog.showmodal = mrOk then
      begin
        fuellfarbe := farbdialog.color;
        updatemenu(True);
        redraw(True);
      end;
    end;
end;

procedure Tpakmaform.mrelativenNullpunktwaehlenClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).relativen_nullpunkt_setzen;
end;

procedure Tpakmaform.mNullpunktloeschenClick(Sender: TObject);
begin
  if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).nullpunkt_loeschen;
end;

function Tpakmaform.getausgabennr(nhandle: thandle): Longint;
var 
  pz, nr: Longint;
begin
  nr := -1;
	pz := 0;
  while (pz < ausgaben.Count) and (nr = -1) do
    begin
			if tgedit(ausgaben.items[pz]).handle = nhandle then nr := pz;
    inc(pz);
  end;
  getausgabennr := nr;
end;

procedure Tpakmaform.taste_in_kern(var msg: tmessage);
var 
  key: Word;
begin
  key := msg.wparam;
  if (key = vk_return) and pakmaform.bstart.Enabled then
  begin
    bstart.down := not bstart.down;
    bstartclick(self);
	end;
  if (key = vk_shift) and pakmaform.beinzelschritt.Enabled then
  begin
		beinzelschritt.down := True;
		beinzelschrittclick(self);
  end;
	if (key = vk_escape) and pakmaform.bstop.Enabled then
	begin
		if FortlaufendeAufnahme then
		begin
      FortlaufendeAufnahme := False;
		end
		else
		begin
			bstop.down := True;
			bstopClick(self);
		end;
	end;
  if (key = vk_space) and pakmaform.bpause.Enabled then
  begin
    bpause.down := not pakmaform.bpause.down;
		bpauseClick(self);
  end;
end;

function Tpakmaform.getNewElementName(element: pelement): String;
var 
  zaehler1, zaehler2, element_zaehler: Longint;
  exists: Boolean;
begin
  element_zaehler := 0;
  repeat
    inc(element_zaehler);
    exists := False;
    for zaehler1 := 0 to ausgaben.Count - 1 do for zaehler2 := 0 to tgedit(ausgaben.items[zaehler1]).liste.Count - 1 do if (pelement(tgedit(ausgaben.items[zaehler1]).liste.items[zaehler2]).Name =
					getElementTypNameFromElement(element) + ' ' + stri(element_zaehler)) and (pelement(tgedit(ausgaben.items[zaehler1]).liste.items[zaehler2]) <> element) then exists := True;
  until not exists;
	getNewElementName := getElementTypNameFromElement(element) + ' ' + stri(element_zaehler);
end;

procedure Tpakmaform.FormResize(Sender: TObject);
begin
  if html_aufruf and (windowstate = wsnormal) then setwindowpos(handle, hwnd_top, screen.Width - Width, 0,0,0,swp_nosize);
  bevelAusschneiden.Visible := ClientWidth >= bEinfuegen.Left + 53;
  bAusschneiden.Visible := bevelAusschneiden.Visible;
	bKopieren.Visible := bevelAusschneiden.Visible;
  bEinfuegen.Visible := bevelAusschneiden.Visible;
end;

procedure Tpakmaform.fenster_bewegt(var msg: tmessage);
begin
  formresize(self);
end;

procedure Tpakmaform.mPAKMAEigenschaftenClick(Sender: TObject);
begin
  PAKMAEinstellungenForm.ShowModal;
end;

procedure Tpakmaform.stempeln_message(var msg: tmessage);
var 
	pz: Longint;
begin
	if msg.wparam = 0 then for pz := 0 to ausgaben.Count - 1 do
    begin
      tgedit(ausgaben.items[pz]).stempel_ein := False;
    end
  else if msg.wparam = 1 then for pz := 0 to ausgaben.Count - 1 do
    begin
			tgedit(ausgaben.items[pz]).stempel_ein := True;
    end
  else if msg.wparam = 2 then for pz := 0 to ausgaben.Count - 1 do
    begin
			tgedit(ausgaben.items[pz]).stempel_zaehler := 0;
    end;
end;

procedure Tpakmaform.mdruckenClick(Sender: TObject);
begin
  bdruckenclick(self);
end;

procedure Tpakmaform.mdruckereinrichtenClick(Sender: TObject);
begin
  druckereinstellendialog.Execute;
end;

procedure Tpakmaform.bdruckenClick(Sender: TObject);
var 
  printfile: textfile;
  zaehler, zaehler2: Longint;
	tempbitmap: tbitmap;
begin
	if activemdichild.ClassName = 'Tvarwindow' then if messagedlg('Sollen die Startwerte gedruckt werden?', mtConfirmation, [mbYes, mbNo], 0) = mrYes then
    begin
      assignprn(printfile);
      rewrite(printfile);
			writeln(printfile, 'PAKMA-Startwerte von "' + strpas(projektfilename) + '":');
      writeln(printfile);
      writeln(printfile, '--- Startwerte-Anfang ---');
      for zaehler := 0 to tvarwindow(activemdichild).sgvars.rowcount - 1 do
			begin
        for zaehler2 := 0 to tvarwindow(activemdichild).sgvars.colcount - 2 do
        begin
          Write(printfile, tvarwindow(activemdichild).sgvars.cells[zaehler2, zaehler]: entry);
					Write(printfile, ' | ');
				end;
				writeln(printfile, tvarwindow(activemdichild).sgvars.cells[tvarwindow(activemdichild).sgvars.colcount - 1,zaehler]: entry);
      end;
			writeln(printfile, '--- Startwerte-Ende ---');
      closefile(printfile);
    end;
  if activemdichild.ClassName = 'Tbereichsgrenzen' then if messagedlg('Sollen die Bereichsgrenzen gedruckt werden?', mtConfirmation, [mbYes, mbNo], 0) = mrYes then
    begin
      assignprn(printfile);
      rewrite(printfile);
      writeln(printfile, 'PAKMA-Bereichsgrenzen von "' + strpas(projektfilename) + '":');
			writeln(printfile);
      writeln(printfile, '--- Bereichsgrenzen-Anfang ---');
			for zaehler := 0 to tbereichsgrenzen(activemdichild).sggrenzen.rowcount - 1 do
			begin
				for zaehler2 := 0 to tbereichsgrenzen(activemdichild).sggrenzen.colcount - 2 do
        begin
          Write(printfile, tbereichsgrenzen(activemdichild).sggrenzen.cells[zaehler2, zaehler]: entry);
          Write(printfile, ' | ');
				end;
        writeln(printfile, tbereichsgrenzen(activemdichild).sggrenzen.cells[tbereichsgrenzen(activemdichild).sggrenzen.colcount - 1,zaehler]: entry);
      end;
			writeln(printfile, '--- Bereichsgrenzen-Ende ---');
			closefile(printfile);
		end;
	if activemdichild.ClassName = 'Tewindow' then if messagedlg('Soll das Kernprogramm gedruckt werden?', mtConfirmation, [mbYes, mbNo], 0) = mrYes then
		begin
			assignprn(printfile);
			rewrite(printfile);
			writeln(printfile, 'PAKMA-Kernprogramm von "' + strpas(projektfilename) + '":');
			writeln(printfile);
			writeln(printfile, '--- Kernprogramm-Anfang ---');
			for zaehler := 0 to tewindow(activemdichild).meditortext.Lines.Count - 1 do writeln(printfile, tewindow(activemdichild).meditortext.Lines[zaehler]);
			writeln(printfile, '--- Kernprogramm-Ende ---');
			closefile(printfile);
		end;
	if activemdichild.ClassName = 'TeXwindow' then if messagedlg('Sollen die Kernprogramm-Erweiterungen gedruckt werden?', mtConfirmation, [mbYes, mbNo], 0) = mrYes then
		begin
			assignprn(printfile);
			rewrite(printfile);
			writeln(printfile, 'PAKMA-Kernprogramm-Erweiterungen von "' + strpas(projektfilename) + '":');
			writeln(printfile);
			writeln(printfile, '--- Kernprogramm-Erweiterungen-Anfang ---');
			writeln(printfile, '--- Initialisierung ---');
			for zaehler := 0 to TeXwindow(activemdichild).mInittext.Lines.Count - 1 do writeln(printfile, TeXwindow(activemdichild).mInittext.Lines[zaehler]);
			writeln(printfile);
			writeln(printfile, '--- Ausgabe ---');
			for zaehler := 0 to TeXwindow(activemdichild).mAusgabeText.Lines.Count - 1 do writeln(printfile, TeXwindow(activemdichild).mAusgabeText.Lines[zaehler]);
			writeln(printfile, '--- Kernprogramm-Erweiterungen-Ende ---');
			closefile(printfile);
		end;
	if activemdichild.ClassName = 'Tgedit' then if
   messagedlg(
    {$ifdef usa}
    'Should the active output window "'
    {$else}
    'Soll das aktive Ausgabefenster "'
    {$endif}
    + activemdichild.Caption +
    {$ifdef usa}
    '" be printed?'
    {$else}
    '" gedruckt werden?'
    {$endif}
    , mtConfirmation, [mbYes, mbNo], 0) = mrYes then
		begin
			screen.cursor := crhourglass;
			tempbitmap := tbitmap.Create;
			try
				printer.BeginDoc;
				tempbitmap.Width := activemdichild.clientwidth;
				tempbitmap.Height := activemdichild.clientheight;
				tempBitmap.Canvas.CopyRect(rect(0, 0, activemdichild.clientwidth, activemdichild.clientheight), TGEdit(activemdichild).Animations_canvas, rect(0, 0, activemdichild.clientwidth, activemdichild.clientheight));
				printer.canvas.StretchDraw(rect(0,0,printer.PageWidth, round(printer.pagewidth * activemdichild.clientheight / activemdichild.clientwidth)), tempBitmap);
				printer.enddoc;
			except
				printer.Abort;
				messagedlg('Beim Drucken ist ein Fehler aufgetreten. Bitte reduzieren Sie evtl. die Druckauflˆsung.', mtError, [mbOK], 0);
			end;
			screen.cursor := crdefault;
			tempbitmap.Free;
		end;
end;

procedure Tpakmaform.mMitKernspeichernunterClick(Sender: TObject);
var 
  ergebnis: Longint;
	msg: tmessage;
begin
  if compiliert = id_nicht_compiliert then
  begin
    if not compiler_vorhanden then messagedlg('Compilierung des Kernprogramms nicht mˆglich, da kein Compiler vorhanden ist!', mtError, [mbOK], 0)
		else
    begin
      if merneutstarten.Enabled then merneutstartenclick(self)
      else mstart_modellclick(self);
			if compiliert <> id_nicht_compiliert then
      begin
				repeat
          application.ProcessMessages;
        until hkern <> 0;
        sendmessage(hkern, wm_fastterminatekern, 0,0);
				endmeldung(msg);
        set_kern_inaktiv;
      end;
      konfspeichern(compiliert <> id_nicht_compiliert);
    end;
  end
  else
  begin
    if not checkstartwerte then ergebnis :=
        messagedlg(
        {$ifdef usa}
        'Beside pure numbers, the start values also contains formulas and/or links to variables. Only number are allowed in order to edit start values in quick run mode. Change start values now?'
        {$else}
        'Die Startwerte enthalten neben reinen Zahlen auch Formeln und/oder Variablenbez¸ge. Zum Bearbeiten der Startwerte im Sofortstart-Modus sind allerdings nur Zahlen erlaubt. Startwerte jetzt ‰ndern?'
        {$endif}
        ,
        mtConfirmation, [mbYes, mbNo, mbCancel], 0)
    else ergebnis := mrNo;
    if ergebnis = mrYes then
    begin
      mstartwerteclick(self);
      exit;
    end
    else if ergebnis = mrCancel then exit
		else konfspeichern(True);
  end;
end;

procedure tpakmaform.goto_runtimemodus;
var 
  datei: file;
  ergebnis: Longint;
begin
  if bereichsgrenzen <> NIL then
  begin
    bereichsgrenzen.bOKClick(Self);
    repeat
      application.ProcessMessages;
    until bereichsgrenzen = NIL;
  end;
  if varwindow <> NIL then
  begin
		varwindow.bOKClick(Self);
    repeat
      application.ProcessMessages;
    until varwindow = NIL;
  end;
	if ewindow <> NIL then
	begin
		ewindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until ewindow = NIL;
	end;
	if eXwindow <> NIL then
	begin
		eXwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until eXwindow = NIL;
	end;
	entwicklungsmodus := False;
	if compiliert = id_nicht_compiliert then
	begin
		mstart_reproduktionclick(self);
		if compiliert <> id_nicht_compiliert then
		begin
			assignfile(datei, td + '\t.err');
			repeat
				application.ProcessMessages;
				{$i-}
				reset(datei);
				{$i+}
			until ioresult = 0;
			closefile(datei);
			if read_errorfile then
			begin
				compiliert := id_start_repro;
				was_erneut_starten := id_start_repro;
			end
			else compiliert := id_nicht_compiliert;
		end;
		if compiliert = id_nicht_compiliert then
		begin
			messagedlg(
      {$ifdef usa}
      'The core program can''t compiled. Therefore it can''t be switched to quick run mode.'
      {$else}
      'Das Kernprogramm konnte nicht compiliert werden! Es kann deswegen nicht in den Sofortstart-Modus gewechselt werden.'
      {$endif}
      , mtError, [mbOK], 0);
			exit;
		end;
	end
	else merneutstartenclick(self);
	aendere_hauptmenue(aktuelles_menue);
	bmodus.Glyph.loadfromresourcename(hinstance, 'runtime2entwicklung');
  bmodus.numglyphs := 1;
  bmodus.hint := {$ifdef usa}'Change to development mode|'
           {$else}'zum Entwicklungs-Modus wechseln|'{$endif};
  updatemenuitems(self);
end;

procedure tpakmaform.goto_entwicklungsmodus;
begin
  if bereichsgrenzen <> NIL then
  begin
    bereichsgrenzen.bOKClick(Self);
    repeat
      application.ProcessMessages;
    until bereichsgrenzen = NIL;
  end;
	if varwindow <> NIL then
  begin
    varwindow.bOKClick(Self);
    repeat
			application.ProcessMessages;
		until varwindow = NIL;
	end;
	if ewindow <> NIL then
	begin
		ewindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until ewindow = NIL;
	end;
	if eXwindow <> NIL then
	begin
		eXwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until eXwindow = NIL;
	end;
	if hkern <> 0 then
	begin
		sendmessage(hkern, wm_fastterminatekern, 0,0);
		repeat
			application.ProcessMessages;
		until not ProjektLauf;
		set_kern_inaktiv;
	end;
	entwicklungsmodus := True;
	aendere_hauptmenue(aktuelles_menue);
	bmodus.Glyph.loadfromresourcename(hinstance, 'entwicklung2runtime');
	bmodus.numglyphs := 1;
	bmodus.hint := {$ifdef usa}'Change to runtime mode|'
           {$else}'zum Sofortstart-Modus wechseln|'{$endif};
	updatemenuitems(self);
end;

procedure Tpakmaform.mmodusClick(Sender: TObject);
var
	ergebnis: Longint;
begin
	if bereichsgrenzen <> NIL then
	begin
		bereichsgrenzen.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until bereichsgrenzen = NIL;
	end;
	if varwindow <> NIL then
	begin
		varwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until varwindow = NIL;
	end;
	if ewindow <> NIL then
	begin
		ewindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until ewindow = NIL;
	end;
	if eXwindow <> NIL then
	begin
		eXwindow.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until eXwindow = NIL;
	end;
	if entwicklungsmodus then
	begin
		if not checkstartwerte then ergebnis :=
				messagedlg( {$ifdef usa}
        'Beside the pure numbers the start values also contain formula and/or links to variables. But only numbers are allowed by editing the start values in runtime mode. Change start value now?'
        {$else}'Die Startwerte enthalten neben reinen Zahlen auch Formeln und/oder Variablenbez¸ge. Zum Bearbeiten der Startwerte im Sofortstart-Modus sind allerdings nur Zahlen erlaubt. Startwerte jetzt ‰ndern?'
        {$endif},
				mtConfirmation, [mbYes, mbNo, mbCancel], 0)
		else ergebnis := mrNo;
		if ergebnis = mrYes then
		begin
			mstartwerteclick(self);
			exit;
		end
		else if ergebnis = mrCancel then exit
		else goto_runtimemodus;
	end
	else goto_entwicklungsmodus;
end;

procedure Tpakmaform.FormKeyDown(Sender: TObject; var Key: Word;
	Shift: TShiftState);
var
	msg: tmessage;
begin
	if sperre_eingaben <> sekeine then exit;
	if (hkern <> 0) then
	begin
		msg.wparam := key;
		taste_in_kern(msg);
	end;
	if not Aendern_Gr and sgeschwindigkeit.Focused then
	begin
		if (key = vk_left) or (key = vk_up) then sgeschwindigkeit.position := sgeschwindigkeit.position - sgeschwindigkeit.LineSize;
		if (key = vk_right) or (key = vk_down) then sgeschwindigkeit.position := sgeschwindigkeit.position + sgeschwindigkeit.LineSize;
	end;
end;

procedure Tpakmaform.mScreenshotspeichernClick(Sender: TObject);
var 
  tempbitmap: tbitmap;
  projekt: String;
begin
  projekt := strpas(projektfullfilename);
  if projekt = '' then bildspeicherndialog.filename := tgedit(ausgaben.items[topausgabe]).titel + '.bmp'
	else
  begin
		if pos('.', projekt) = 0 then projekt := projekt + '_' + tgedit(ausgaben.items[topausgabe]).titel + '.bmp'
		else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '_' + tgedit(ausgaben.items[topausgabe]).titel + '.bmp';
    bildspeicherndialog.filename := projekt;
  end;
  bildspeicherndialog.initialdir := lade_dir;
	chdir(lade_dir);
	tempbitmap := tbitmap.Create;
	tempbitmap.Width := tgedit(ausgaben.items[topausgabe]).clientwidth;
	tempbitmap.Height := tgedit(ausgaben.items[topausgabe]).clientheight;
	tempbitmap.Canvas.copyrect(rect(0,0,Width, Height), tgedit(ausgaben.items[topausgabe]).canvas, rect(0,0,Width, Height));
	if bildspeicherndialog.Execute then
  begin
		if pos('.', bildspeicherndialog.filename) = 0 then bildspeicherndialog.filename := bildspeicherndialog.filename + '.bmp';
		tempbitmap.savetofile(bildspeicherndialog.filename);
	end;
	tempbitmap.Free;
end;

procedure tpakmaform.kern_getcomvalue(var msg: tmessage);
begin
	GetSeriellValue(msg.wparam);
end;

procedure tpakmaform.kern_initcomdevice(var msg: tmessage);
begin
	if hkern <> 0 then initcomdevice(msg.wparam);
end;

procedure Tpakmaform.mSerielleGeraetedefinierenClick(Sender: TObject);
begin
  PakmaEingebegeraetForm.showmodal;
end;

procedure Tpakmaform.StatusBarDrawPanel(StatusBar: TStatusBar;
	Panel: TStatusPanel; const Rect: TRect);
begin
  if closeall then exit;
  if (runtime_bmp = nil) or (visedit_bmp = nil) or (was_zuerst_laden_bmp = nil) then exit;
  if (runtime_bmp.Handle = 0) or (visedit_bmp.Handle = 0) or (was_zuerst_laden_bmp.Handle = 0) then exit;
  if projektoptionen.kern_compiliert <> id_nicht_compiliert then statusbar.Canvas.copyrect(classes.rect(statusbar.panels[0].Width + 3,3,statusbar.panels[0].Width + 19,19),
      runtime_bmp.canvas, classes.rect(0,0,16,16))
  else statusbar.Canvas.copyrect(classes.rect(statusbar.panels[0].Width + 3,3,statusbar.panels[0].Width + 19,19), runtime_bmp.canvas, classes.rect(16,0,32,16));
	if projektoptionen.visedit then
  begin
    statusbar.Canvas.copyrect(classes.rect(statusbar.panels[0].Width + 23,3,statusbar.panels[0].Width + 39,19), visedit_bmp.canvas, classes.rect(0,0,16,16));
		case projektoptionen.was_zuerst_laden of
			cspakma: statusbar.Canvas.copyrect(classes.rect(statusbar.panels[0].Width + 43,3,statusbar.panels[0].Width + 89,19), was_zuerst_laden_bmp.canvas, classes.rect(0,0,46,16));
      csvisedit: statusbar.Canvas.copyrect(classes.rect(statusbar.panels[0].Width + 43,3,statusbar.panels[0].Width + 89,19), was_zuerst_laden_bmp.canvas, classes.rect(46,0,92,16));
      csfragen: statusbar.Canvas.copyrect(classes.rect(statusbar.panels[0].Width + 43,3,statusbar.panels[0].Width + 89,19), was_zuerst_laden_bmp.canvas, classes.rect(92,0,138,16));
    end;
  end
  else statusbar.Canvas.copyrect(classes.rect(statusbar.panels[0].Width + 23,3,statusbar.panels[0].Width + 39,19), visedit_bmp.canvas, classes.rect(16,0,32,16));
end;

procedure Tpakmaform.StatusBarResize(Sender: TObject);
begin
  if projektoptionen.visedit then statusbar.panels[0].Width := statusbar.Width - 90 
  else statusbar.panels[0].Width := statusbar.Width - 40;
end;

procedure Tpakmaform.erstelle_kern_elementindex;
var
	zaehler1, zaehler2: Integer;
  liste: TStringList;
begin
  liste := TStringList.Create;
  for zaehler1 := 0 to ausgaben.Count - 1 do
  begin
    liste.add('Ausgabefenster__');
    liste.add(uppercase(tgedit(ausgaben.at(zaehler1)).titel));
		for zaehler2 := 0 to tgedit(ausgaben.at(zaehler1)).liste.Count - 1 do liste.add(uppercase(pelement(tgedit(ausgaben.at(zaehler1)).liste.at(zaehler2)).Name));
  end;
  liste.savetofile(td + '\elemente.tmp');
	liste.Free;
end;

procedure Tpakmaform.kern_setzelinienfarbe(var msg: tmessage);
var 
  ausgabefenster: tgedit;
  element: pelement;
begin
  if hkern <> 0 then
  begin
    ausgabefenster := tgedit(ausgaben.at(msg.wparam div 256));
		element := pelement(ausgabefenster.liste.at(msg.wparam mod 256));
		if (element.typ <> ed_graph) and (element.typ <> ed_zeigerinstrument) and (element.typ <> ed_Skala) and (element.typ <> ed_Video) and not element.in_hintergrund_zeichnen then
		begin
			if get4bitcolor(msg.lparam) = -1 then
			begin
				messagedlg('Dem Ausgabe-Element "' + element.Name + '" vom Ausgabefenster "' + ausgabefenster.titel + '" sollte die Linienfarbe ' + stri(msg.lparam) +
					' zugewiesen werden. Es sind aber nur Farbkonstanten zwischen 1 und 16 erlaubt.', mtInformation, [mbOK], 0);
				bstopclick(self);
      end
      else case element.typ of
          ed_balken: pbalken(element).eigen.bfarbe := get4bitcolor(msg.lparam);
          else element.l_farbe := get4bitcolor(msg.lparam);
        end;
    end
		else
    begin
      messagedlg('Dem Ausgabe-Element "' + element.Name + '" vom Ausgabefenster "' + ausgabefenster.titel +
				'" sollte eine Linienfarbe zugewiesen werden. Dies ist jedoch nicht bei Graphen, Zeigerinstrumenten, Skalen, Videos und Animationselementen mˆglich, die in den Hintergrund gezeichnet werden!',
				mtInformation, [mbOK], 0);
			bstopclick(self);
		end;
	end;
end;

procedure Tpakmaform.kern_setzefuellfarbe(var msg: tmessage);
var
	ausgabefenster: tgedit;
	element: pelement;
begin
	if hkern <> 0 then
	begin
		ausgabefenster := tgedit(ausgaben.at(msg.wparam div 256));
		element := pelement(ausgabefenster.liste.at(msg.wparam mod 256));
		if (element.typ <> ed_graph) and (element.typ <> ed_zeigerinstrument) and (element.typ <> ed_Skala) and (element.typ <> ed_Video) and not element.in_hintergrund_zeichnen then
		begin
			if get4bitcolor(msg.lparam) = -1 then
			begin
				messagedlg('Dem Ausgabe-Element "' + element.Name + '" vom Ausgabefenster "' + ausgabefenster.titel + '" sollte die F¸llfarbe ' + stri(msg.lparam) +
					' zugewiesen werden. Es sind aber nur Farbkonstanten zwischen 1 und 16 erlaubt.', mtInformation, [mbOK], 0);
				bstopclick(self);
			end
			else case element.typ of
					ed_grossanzeige: element.l_farbe := get4bitcolor(msg.lparam);
					ed_balken: pbalken(element).eigen.bfarbe := get4bitcolor(msg.lparam);
					else element.f_farbe := get4bitcolor(msg.lparam);
				end;
		end
		else
		begin
			messagedlg('Dem Ausgabe-Element "' + element.Name + '" vom Ausgabefenster "' + ausgabefenster.titel +
				'" sollte eine F¸llfarbe zugewiesen werden. Dies ist jedoch nicht bei Graphen, Zeigerinstrumenten, Skalen, Videos und Animationselementen mˆglich, die in den Hintergrund gezeichnet werden!',
				mtInformation, [mbOK], 0);
			bstopclick(self);
		end;
	end;
end;

procedure Tpakmaform.kern_cleargraf_einen(var msg: tmessage);
var 
  ausgabefenster: tgedit;
  element: pelement;
  scr: hdc;
begin
  if hkern <> 0 then
  begin
    ausgabefenster := tgedit(ausgaben.at(msg.wparam div 256));
    element := pelement(ausgabefenster.liste.at(msg.wparam mod 256));
		if element.typ = ed_graph then
		begin
			scr := getdc(ausgabefenster.handle);
			callgetmessung_cleargraf(scr, ausgabefenster, pgrafenfenster(element));
			releasedc(ausgabefenster.handle, scr);
		end
		else
		begin
			messagedlg('Der Befehl "Graf_loeschen" wurde f¸r das Element "' + element.Name + '" vom Ausgabefenster "' + ausgabefenster.titel + '" aufgerufen. Dies ist jedoch nur bei Grafen mˆglich!',
        mtInformation, [mbOK], 0);
      bstopclick(self);
    end;
	end;
end;

procedure Tpakmaform.CallGetMessung_cleargraf(scr: hdc; p: tgedit; teil: pgrafenfenster);
var
	c, d: Integer;
	thepen, oldpen: hpen;
begin
	if not PEbene(p.Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
	if teil^.typ = ed_graph then
	begin
		if global_zwischenspeichern then
		begin
			if (p.bild_status <> id_bild_keines) and (p.bild_status = id_bild_an) then
				bitblt(p.Hintergrund_DC, Teil.startpos.x - 5, Teil.startpos.y, Teil.endpos.x - Teil.startpos.x + 10, Teil.endpos.y - Teil.startpos.y + 15, p.bild_bitmap.canvas.handle, Teil.startpos.x,Teil.startpos.y,srccopy)
			else bitblt(p.Hintergrund_DC, Teil.startpos.x - 5, Teil.startpos.y, Teil.endpos.x - Teil.startpos.x + 10, Teil.endpos.y - Teil.startpos.y + 15, p.Hintergrund_DC, Teil.startpos.x,Teil.startpos.y,whiteness);
			PGrafenFenster(Teil).First := True;
			PGrafenFenster(Teil).GetVarData;
			PGrafenFenster(Teil).Zeichnen(p.Hintergrund_DC);
		end
		else
		begin
			bitblt(scr, Teil.startpos.x - 5, Teil.startpos.y, Teil.endpos.x - Teil.startpos.x + 10, Teil.endpos.y - Teil.startpos.y + 15, scr, Teil.startpos.x,Teil.startpos.y,whiteness);
			PGrafenFenster(Teil).First := True;
			PGrafenFenster(Teil).GetVarData;
			PGrafenFenster(Teil).Zeichnen(scr);
		end;
	end;
end;

procedure Tpakmaform.mAutofunktionenClick(Sender: TObject);
begin
	if ActiveMDIChild.ClassName = 'Tewindow' then
	begin
		autofunktionenform.cid_aindent.Checked := ewindow.AutoFunktionen.autoindent;
		autofunktionenform.cid_acheck.Checked := ewindow.AutoFunktionen.autosyntax;
		autofunktionenform.cid_aassign.Checked := ewindow.AutoFunktionen.autoassignments;
		autofunktionenform.cid_aformat.Checked := ewindow.AutoFunktionen.autoinstrformat;
		autofunktionenform.cid_akompr.Checked := ewindow.AutoFunktionen.autokompr;
		if autofunktionenform.showmodal = mrOk then
		begin
			ewindow.AutoFunktionen.autoindent := autofunktionenform.cid_aindent.Checked;
			ewindow.AutoFunktionen.autosyntax := autofunktionenform.cid_acheck.Checked;
			ewindow.AutoFunktionen.autoassignments := autofunktionenform.cid_aassign.Checked;
			ewindow.AutoFunktionen.autoinstrformat := autofunktionenform.cid_aformat.Checked;
			ewindow.AutoFunktionen.autokompr := autofunktionenform.cid_akompr.Checked;
		end;
	end;
	if ActiveMDIChild.ClassName = 'TeXwindow' then
	begin
		autofunktionenform.cid_aindent.Checked := eXwindow.AutoFunktionen.autoindent;
		autofunktionenform.cid_acheck.Checked := eXwindow.AutoFunktionen.autosyntax;
		autofunktionenform.cid_aassign.Checked := eXwindow.AutoFunktionen.autoassignments;
		autofunktionenform.cid_aformat.Checked := eXwindow.AutoFunktionen.autoinstrformat;
		autofunktionenform.cid_akompr.Checked := eXwindow.AutoFunktionen.autokompr;
		if autofunktionenform.showmodal = mrOk then
		begin
			eXwindow.AutoFunktionen.autoindent := autofunktionenform.cid_aindent.Checked;
			eXwindow.AutoFunktionen.autosyntax := autofunktionenform.cid_acheck.Checked;
			eXwindow.AutoFunktionen.autoassignments := autofunktionenform.cid_aassign.Checked;
			eXwindow.AutoFunktionen.autoinstrformat := autofunktionenform.cid_aformat.Checked;
			eXwindow.AutoFunktionen.autokompr := autofunktionenform.cid_akompr.Checked;
		end;
	end;
end;

procedure Tpakmaform.mTextueberpruefungClick(Sender: TObject);
var
	zaehler, altsel: Longint;
	curr_line, prev_line, next_line, oldline, new_prev_line: String;
	d: Boolean;

	procedure Ueberpruefe(Text: TRichEdit);
	var zaehler: Longint;
	begin
		with Text do
		begin
			if eXwindow.AutoFunktionen.autoindent or eXwindow.AutoFunktionen.autosyntax or eXwindow.AutoFunktionen.autokompr or eXwindow.AutoFunktionen.autoassignments or eXwindow.AutoFunktionen.autoinstrformat then
			begin
				eXwindow.stack_pos := 0;
				for zaehler := 0 to Lines.Count - 1 do
				begin
					curr_line := Lines[zaehler];
					if zaehler < Lines.Count - 1 then next_line := Lines[zaehler + 1]
					else next_line := '';
					if zaehler > 0 then prev_line := Lines[zaehler - 1]
					else prev_line := '';
					oldline := curr_line;
					if eXwindow.AutoFunktionen.autokompr then curr_line := kompr(curr_line);
					if eXwindow.AutoFunktionen.autoassignments then curr_line := convert_assignment(curr_line);
					if eXwindow.AutoFunktionen.autoinstrformat then
					begin
						new_prev_line := prev_line;
						curr_line := convert_instrformat(curr_line, prev_line, next_line, zaehler, new_prev_line);
						if zaehler > 0 then Lines[zaehler - 1] := new_prev_line;
					end;
					if eXwindow.AutoFunktionen.autosyntax then d := eXwindow.check_strukt(curr_line, zaehler)
					else d := True;
					if eXwindow.AutoFunktionen.autoindent then curr_line := eXwindow.indent(curr_line, prev_line);
					if oldline <> curr_line then Lines[zaehler] := curr_line;
					if not d then break;
				end;
				if eXwindow.AutoFunktionen.autosyntax and d then d := eXwindow.check_strukt('allestrukturenabgearbeitet', zaehler);
				if d then
				begin
					selstart := 0;
					sellength := 0;
				end;
			end;
		end;
	end;
begin
	if ActiveMDIChild.ClassName = 'Tewindow' then with ewindow.meditortext do
		begin
			if ewindow.AutoFunktionen.autoindent or ewindow.AutoFunktionen.autosyntax or ewindow.AutoFunktionen.autokompr or ewindow.AutoFunktionen.autoassignments or ewindow.AutoFunktionen.autoinstrformat then
			begin
				ewindow.stack_pos := 0;
				for zaehler := 0 to Lines.Count - 1 do
				begin
					curr_line := Lines[zaehler];
					if zaehler < Lines.Count - 1 then next_line := Lines[zaehler + 1]
					else next_line := '';
					if zaehler > 0 then prev_line := Lines[zaehler - 1]
					else prev_line := '';
					oldline := curr_line;
					if ewindow.AutoFunktionen.autokompr then curr_line := kompr(curr_line);
					if ewindow.AutoFunktionen.autoassignments then curr_line := convert_assignment(curr_line);
					if ewindow.AutoFunktionen.autoinstrformat then
					begin
						new_prev_line := prev_line;
						curr_line := convert_instrformat(curr_line, prev_line, next_line, zaehler, new_prev_line);
						if zaehler > 0 then ewindow.meditortext.Lines[zaehler - 1] := new_prev_line;
					end;
					if ewindow.AutoFunktionen.autosyntax then d := ewindow.check_strukt(curr_line, zaehler)
					else d := True;
					if ewindow.AutoFunktionen.autoindent then curr_line := ewindow.indent(curr_line, prev_line);
					if oldline <> curr_line then Lines[zaehler] := curr_line;
					if not d then break;
				end;
				if ewindow.AutoFunktionen.autosyntax and d then d := ewindow.check_strukt('allestrukturenabgearbeitet', zaehler);
				if d then
				begin
					selstart := 0;
					sellength := 0;
				end;
			end;
		end;
	if ActiveMDIChild.ClassName = 'TeXwindow' then
	begin
		Ueberpruefe(eXwindow.mInittext);
		Ueberpruefe(eXwindow.mAusgabetext);
	end;
end;

procedure Tpakmaform.FormKeyPress(Sender: TObject; var Key: Char);
begin
	if sperre_eingaben <> sekeine then exit;
	if hkern <> 0 then sendmessage(hkern, wm_kern_taste_gedrueckt, Ord(key), 0);
end;

procedure Tpakmaform.manimationselementeuebersichtClick(Sender: TObject);
begin
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.hide
	else animationselementeuebersichtform.Show;
end;

procedure Tpakmaform.bmodellClick(Sender: TObject);
begin
	if hkern <> 0 then mstart_modellclick(self);
end;

procedure Tpakmaform.breproduktionClick(Sender: TObject);
begin
	if hkern <> 0 then mstart_reproduktionclick(self);
end;

procedure Tpakmaform.boriginalClick(Sender: TObject);
begin
	if hkern <> 0 then mstart_originalclick(self);
end;

procedure Tpakmaform.mRueckgaengigClick(Sender: TObject);
begin
	if mbearbeiten_editor.Visible then
	begin
		if ActiveMDIChild.ClassName = 'Tewindow' then ewindow.meditortext.undo;
		if ActiveMDIChild.ClassName = 'TeXwindow' then if exwindow.pcEditorText.ActivePage = exwindow.tsInit then eXwindow.mInittext.undo
		else eXwindow.mAusgabetext.undo;
	end;
end;

procedure tpakmaform.minimieren(var msg: tmessage);
begin
	case msg.wparam of
		SC_MINIMIZE:
		begin
			windowstate := wsminimized;
			if (hKern <> 0) and not bPause.Down then
			begin
				bPause.Down := True;
				bPauseClick(Self);
			end;
		end;
		SC_RESTORE, SC_MAXIMIZE:
		begin
			defwindowproc(handle, msg.Msg, msg.WParam, msg.LParam);
			if (hKern <> 0) and bPause.Down then
			begin
				bPause.Down := False;
				bPauseClick(Self);
			end;
		end;
		else defwindowproc(handle, msg.Msg, msg.WParam, msg.LParam);
	end;
end;

procedure Tpakmaform.mgraphendatenimmerzeichnenClick(Sender: TObject);
var 
  zaehler: Longint;
begin
	mgraphendatenimmerzeichnen.Checked := not mgraphendatenimmerzeichnen.Checked;
	mgraphendatenimmerzeichnen_runtime.Checked := not mgraphendatenimmerzeichnen_runtime.Checked;
  for zaehler := 0 to ausgaben^.Count - 1 do tgedit(ausgaben.items[zaehler]).neu_zeichnen;
end;

procedure tpakmaform.kern_vorb_seriell(var msg: tmessage);
begin
	SetSeriellAblage(msg.wparam, msg.lparam);
end;

procedure Tpakmaform.bausschneidenClick(Sender: TObject);
begin
	if activemdichild.ClassName = 'Tgedit' then mausschneiden2click(pakmaform);
	if activemdichild.ClassName = 'Tewindow' then mausschneiden1click(pakmaform);
	if activemdichild.ClassName = 'TeXwindow' then mausschneiden1click(pakmaform);
end;

procedure Tpakmaform.bkopierenClick(Sender: TObject);
begin
  if activemdichild.ClassName = 'Tgedit' then mkopieren2click(pakmaform);
	if activemdichild.ClassName = 'Tewindow' then mkopieren1click(pakmaform);
	if activemdichild.ClassName = 'TeXwindow' then mkopieren1click(pakmaform);
end;

procedure Tpakmaform.beinfuegenClick(Sender: TObject);
begin
  if activemdichild.ClassName = 'Tgedit' then meinfuegen2click(pakmaform);
	if activemdichild.ClassName = 'Tewindow' then meinfuegen1click(pakmaform);
	if activemdichild.ClassName = 'TeXwindow' then meinfuegen1click(pakmaform);
end;

procedure Tpakmaform.blinktimerTimer(Sender: TObject);
begin
  if ablaufbutton_warten then bstart.Glyph.LoadFromResourceName(hinstance, 'ABLAUF_NORMAL')
  else bstart.Glyph.LoadFromResourceName(hinstance, 'ABLAUF_WARTEN');
  ablaufbutton_warten := not ablaufbutton_warten;
end;

procedure Tpakmaform.ablaufbutton_blinken(var msg: tmessage);
begin
	if msg.wparam = 1 then
	begin
		blinktimer.Enabled := True;
		bstart.down := False;
		if msg.lparam = 1 then bstart.Hint := 'Ablauf r¸cksetzen|'
		else
		begin
			if AblaufCounter = 0 then bstart.Hint := 'Ablauf starten|'
			else bstart.Hint := 'Ablauf neu starten|';
		end;
		Inc(AblaufCounter);
	end
	else
	begin
		ablaufbutton_warten := False;
		blinktimer.Enabled := False;
		bstart.Glyph.LoadFromResourceName(hinstance, 'ABLAUF_NORMAL');
		bstart.Hint := 'Ablauf-Steuerung|';
	end;
	if (msg.wparam = 0) or (msg.lparam = 0) then enable_startschieber(bstart.down);
end;

procedure tpakmaform.kern_getimportvalue(var msg: tmessage);
begin
	GetImportValue(msg.wparam);
end;

procedure tpakmaform.kern_vorb_import(var msg: tmessage);
begin
	SetImportAblage(msg.lparam);
end;

procedure tpakmaform.kern_neue_zeile_import(var msg: tmessage);
begin
	NewLineImport(msg.lparam);
end;

procedure Tpakmaform.mtoolleisteClick(Sender: TObject);
begin
  if neueelementeform.showing then neueelementeform.hide 
  else neueelementeform.Show;
end;

procedure Tpakmaform.mEbenenFensterClick(Sender: TObject);
begin
  if ebenenform.showing then ebenenform.hide 
  else ebenenform.Show;
end;

procedure Tpakmaform.mebenengruppenClick(Sender: TObject);
begin
(*  if ebenengruppenform.showing then ebenengruppenform.hide
  else ebenengruppenform.Show;*)
end;

procedure Tpakmaform.enable_startschieber(state: Boolean);
var 
  zaehler1, zaehler2: Longint;
begin
	if closeall then exit;
	for zaehler1 := 0 to ausgaben.Count - 1 do for zaehler2 := 0 to tgedit(ausgaben.items[zaehler1]).liste.Count - 1 do
      if pelement(tgedit(ausgaben.items[zaehler1]).liste.at(zaehler2)).typ = ed_schieber then
      begin
				pschieber(tgedit(ausgaben.items[zaehler1]).liste.at(zaehler2)).S_Schieber.Enabled := not pschieber(tgedit(ausgaben.items[zaehler1]).liste.at(zaehler2)).startschieber or
          ((pschieber(tgedit(ausgaben.items[zaehler1]).liste.at(zaehler2)).startschieber) and not state);
      end;
end;

procedure Tpakmaform.kern_element_sichtbar(var msg: tmessage);
var
	ausgabefenster: tgedit;
	element: pelement;
	dc: hdc;
begin
	if hkern <> 0 then
	begin
		ausgabefenster := tgedit(ausgaben.at(msg.wparam div 256));
		element := pelement(ausgabefenster.liste.at(msg.wparam mod 256));
		if (((element.typ < ed_ausgabe) or (element.typ = ed_grossanzeige)) and not element.in_hintergrund_zeichnen) or (element.typ = ed_schieber) then
		begin
			if element.typ = ed_schieber then
			begin
				pschieber(element).S_Schieber.Visible := Boolean(msg.lparam) and PEbene(ausgabefenster.Ebenen.Items[pschieber(element).ebene]).Daten.Sichtbar;
			end;
//			else
			begin
				if (msg.lparam = 0) and not global_zwischenspeichern then
				begin
					dc := getdc(ausgabefenster.handle);
					setbkmode(dc, opaque);
					element.loeschen(dc);
					releasedc(ausgabefenster.handle, dc);
				end;
				element.sichtbar := Boolean(msg.lparam);
			end;
		end
		else
		begin
			messagedlg('Das Ausgabe-Element "' + element.Name + '" vom Ausgabefenster "' + ausgabefenster.titel +
				'" sollte (un-)sichtbar gemacht werden. Dies ist jedoch nur bei Animationselementen mˆglich, die nicht in den Hintergrund gezeichnet werden!', mtInformation, [mbOK], 0);
			bstopclick(pakmaform);
		end;
	end;
end;

procedure Tpakmaform.mGitterEigenschaftenClick(Sender: TObject);
begin
	gitterform.showmodal;
end;

procedure Tpakmaform.mGitteranzeigenClick(Sender: TObject);
var 
  zaehler: Integer;
begin
  gitteranzeigen := not gitteranzeigen;
  updatemenuitems(pakmaform);
  for zaehler := 0 to ausgaben.Count - 1 do tgedit(ausgaben.items[zaehler]).neu_zeichnen;
end;

procedure Tpakmaform.bgitteranzeigenClick(Sender: TObject);
begin
  gitteranzeigen := not bgitteranzeigen.down;
  mgitteranzeigenclick(pakmaform);
end;

procedure TPakmaform.bAndereFensterClick(Sender: TObject);
var
	PopUpPoint: TPoint;
begin
	PopUpPoint := ClientToScreen(Point(bAndereFenster.Left, bAndereFenster.Top + bAndereFenster.Height - 1));
	pmAndereFenster.Popup(PopUpPoint.x, PopupPoint.y);
end;

procedure TPakmaform.pmAndereFensterClick(Sender: TObject);
begin
	TGEdit(Ausgaben.Items[(Sender as TMenuItem).Tag]).Show;
	if TGEdit(Ausgaben.Items[(Sender as TMenuItem).Tag]).WindowState = wsMinimized then TGEdit(Ausgaben.Items[(Sender as TMenuItem).Tag]).WindowState := wsNormal;
end;

procedure TPakmaform.pmAndereFensterPopup(Sender: TObject);
var
  Zaehler: Integer;
  MenuItem: TMenuItem;
begin
	with pmAndereFenster do
  begin
    Items.Clear;
    for Zaehler := Ausgaben.Count downto 1 do
		begin
      MenuItem := TMenuItem.Create(pakmaform);
      MenuItem.Tag := Zaehler - 1;
			MenuItem.Caption := '&' + Stri(Zaehler) + ': ' + Trim(TGEdit(Ausgaben.Items[Zaehler - 1]).Titel);
      if ActiveMDIChild = TGEdit(Ausgaben.Items[Zaehler - 1]) then MenuItem.Checked := True;
			MenuItem.OnClick := pmAndereFensterClick;
      Items.Add(MenuItem);
		end;
  end;
end;

procedure TPakmaform.SetzeTitel;
var
	AktiveEbeneString, DateiName, ModusName: String;
begin
	DateiName := StrPas(ProjektFullFileName);
	if DateiName <> '' then DateiName := ' - [' + DateiName + ']';
	AktiveEbeneString := '';
	if EntwicklungsModus and Aendern_gr and (Ausgaben.Count > 0) and (AltTopAusgabe <> -1) and (TGEdit(Ausgaben.Items[AltTopAusgabe]).Aendern) then AktiveEbeneString := ' (' + PEbene(TGEdit(Ausgaben.Items[AltTopAusgabe]).Ebenen.Items[TGEdit(Ausgaben.Items[AltTopAusgabe]).AktiveEbene]).Daten.Name + ')';
	ModusName := '';
	if Netz and not Repro then ModusName := ' (Netzversion)'
	else if Netz and Repro then ModusName := ' (Netzversion; nur Reproduktion)'
	else if not Netz and Repro then ModusName := ' (nur Reproduktion)';
	Caption := PAKMAName + ModusName + DateiName + AktiveEbeneString;
end;

procedure TPakmaform.ResetGitter;
begin
	gitteranzeigen := False;
	gitterursprungx := 0;
  gitterursprungy := 0;
	gitterweite := 10;
  gitterposition := gpvorallenelementen;
	gitterfarbe := clsilver;
end;

procedure TPakmaform.pmEbenenGruppenClick(Sender: TObject);
begin
	if EntwicklungsModus then Glob_Changed := True;
  TGEdit(Ausgaben.Items[AltTopAusgabe]).GewaehlteEbenenGruppe := (Sender as TMenuItem).Tag;
  Ebenenform.Update;
  Ebenenform.cEbenenGruppeClick(pakmaform);
end;

procedure Tpakmaform.bEbenenGruppenClick(Sender: TObject);
var
  PopUpPoint: TPoint;
begin
  PopUpPoint := ClientToScreen(Point(bEbenenGruppen.Left, bEbenenGruppen.Top + bEbenenGruppen.Height - 1));
  pmEbenenGruppen.Popup(PopUpPoint.x, PopupPoint.y);
end;

procedure Tpakmaform.pmEbenenGruppenPopup(Sender: TObject);
var
	Zaehler: integer;
	MenuItem: TMenuItem;
begin
	pmEbenenGruppen.Items.Clear;
  for Zaehler := 0 to TGEdit(Ausgaben.Items[AltTopAusgabe]).EbenenGruppen.Count - 1 do
  begin
		MenuItem := TMenuItem.Create(pakmaform);
    MenuItem.Tag := Zaehler;
    MenuItem.Caption := '&' + Stri(TGEdit(Ausgaben.Items[AltTopAusgabe]).EbenenGruppen.Count - Zaehler) + ': ' + Trim(PEbenenGruppe(TGEdit(Ausgaben.Items[AltTopAusgabe]).EbenenGruppen.Items[Zaehler]).Daten.Name);
		MenuItem.Checked := Zaehler = TGEdit(Ausgaben.Items[AltTopAusgabe]).GewaehlteEbenenGruppe;
    MenuItem.OnClick := pmEbenenGruppenClick;
    pmEbenenGruppen.Items.Insert(Zaehler, MenuItem);
  end;
end;

procedure Tpakmaform.msSerielleMessdatenClick(Sender: TObject);
var
	ergebnis: Byte;
	projekt, laufwerk: shortstring;
	datei: file;
begin
	speicherndialog.title := 'Serielle Meﬂdaten speichern unter';
	speicherndialog.filter := 'PAKMA Meﬂdaten (*.sdt)|*.sdt';
	speicherndialog.initialdir := lade_dir;
	projekt := strpas(projektfullfilename);
	if projekt = '' then speicherndialog.filename := '*.sdt'
	else
	begin
		if pos('.', projekt) = 0 then projekt := projekt + '.sdt'
		else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '.sdt';
		speicherndialog.filename := projekt;
	end;
	if speicherndialog.Execute then
	begin
		if pos('.', speicherndialog.FileName) = 0 then speicherndialog.FileName := speicherndialog.FileName + '.sdt';
		laufwerk := speicherndialog.filename;{&SB33: neu}
		if laufwerk[1] in ['A'..'Z'] then
		begin
			ergebnis := speichere_serielle_messdaten(td + '\smessdat.tmp', False);
			if fileexists(td + '\smessdat.tmp') then
			begin
				if datei_kopieren(td + '\smessdat.tmp', laufwerk) <> mrOk then
				begin
					messagedlg('Die seriellen Meﬂdaten kˆnnen nicht gespeichert werden, weil nicht gen¸gend Platz vorhanden oder der Datentr‰ger nicht beschreibbar ist!', mtError, [mbOK], 0);
					msseriellemessdatenclick(pakmaform);
					exit;
				end;
				datei_loeschen(td + '\smessdat.tmp');
			end;
		end
		else ergebnis := speichere_serielle_messdaten(speicherndialog.FileName, False);
		if ergebnis <> id_ok then msseriellemessdatenclick(pakmaform);
	end;
end;

procedure Tpakmaform.msSerielleMessdatenExportierenClick(Sender: TObject);
var Projekt, Laufwerk: String;
		Ergebnis: Integer;

	function speichere_sid(dateiname: shortstring; ueberschreiben: Boolean): Byte;
	var dest: TextFile;
			ComPortBenutzt, ComPortMausBenutzt: array[1..4] of Boolean;
			speichern, ComPorts, ComPortsMaus, Zaehler, Zaehler2, MaxAnzahl, Zaehler3: Longint;
			Zeile: String;
	begin
		speichern := datei_speicherbar(dateiname, ueberschreiben);
		if speichern = id_ok then
		begin
			assignfile(dest, dateiname);
			rewrite(dest);
			writeln(dest, '%%identifier,sid');
			writeln(dest, '%%title,'+speicherndialog.FileName);
			writeln(dest, '%%filedescription,erzeugt von PAKMA');
			ComPorts := 0;
			ComPortsMaus := 0;
			MaxAnzahl := 0;
			for Zaehler := 1 to 4 do
			begin
				ComPortBenutzt[Zaehler] := False;
				for Zaehler2 := 1 to 8 do if Serielle_Werte[Zaehler].Daten[Zaehler2].Anzahl > 0 then
				begin
					ComPortBenutzt[Zaehler] := True;
					MaxAnzahl := Maximum(MaxAnzahl, Serielle_Werte[Zaehler].Daten[Zaehler2].Anzahl);
				end;
				if ComPortBenutzt[Zaehler] then Inc(ComPorts);

				ComPortMausBenutzt[Zaehler] := False;
				for Zaehler2 := 1 to 8 do if SerielleMaus_Werte[Zaehler].Daten[Zaehler2].Anzahl > 0 then
				begin
					ComPortMausBenutzt[Zaehler] := True;
					MaxAnzahl := Maximum(MaxAnzahl, SerielleMaus_Werte[Zaehler].Daten[Zaehler2].Anzahl);
				end;
				if ComPortMausBenutzt[Zaehler] then Inc(ComPortsMaus);
			end;
			writeln(dest, '%%datasize,' + Stri(ComPorts * 8 + ComPortsMaus * 16) + ',' + Stri(MaxAnzahl));
			for Zaehler := 1 to 4 do if ComPortBenutzt[Zaehler] then writeln(dest, '%%comment, Com-Port ' + Stri(Zaehler) +'-Daten vorhanden');
			for Zaehler := 1 to 4 do if ComPortMausBenutzt[Zaehler] then writeln(dest, '%%comment, Com-Port ' + Stri(Zaehler) +'-Mausdaten (x; y) vorhanden');
			for Zaehler3 := 1 to MaxAnzahl do
			begin
				Zeile := '';
				for Zaehler2 := 1 to 8 do
				begin
					for Zaehler := 1 to 4 do if ComPortBenutzt[Zaehler] then
						if Zaehler3 > Serielle_Werte[Zaehler].Daten[Zaehler2].Anzahl then Zeile := Zeile + '0,'
						else Zeile := Zeile + Strr(Serielle_Werte[Zaehler].Daten[Zaehler2].Werte[Zaehler3 - 1], -1) + ',';
				end;

				for Zaehler2 := 1 to 8 do
				begin
					for Zaehler := 1 to 4 do if ComPortMausBenutzt[Zaehler] then
						if Zaehler3 > SerielleMaus_Werte[Zaehler].Daten[Zaehler2].Anzahl then Zeile := Zeile + '0, 0,'
						else Zeile := Zeile + Stri(SerielleMaus_Werte[Zaehler].Daten[Zaehler2].Werte[Zaehler3 - 1].x) + ',' +
							Stri(SerielleMaus_Werte[Zaehler].Daten[Zaehler2].Werte[Zaehler3 - 1].y) + ',';
				end;
				writeln(dest, Copy(Zeile, 1, Length(Zeile) - 1));
			end;
			closefile(dest);
			speichere_sid := id_ok;
		end
		else speichere_sid := speichern;
	end;
begin
	speicherndialog.title := 'Serielle Meﬂdaten exportieren';
	speicherndialog.filter := 'Meﬂdaten CSV-Format (*.csv)|*.csv';
	speicherndialog.initialdir := lade_dir;
	projekt := strpas(projektfullfilename);
	if projekt = '' then speicherndialog.filename := '*.csv'
	else
	begin
		if pos('.', projekt) = 0 then projekt := projekt + '.csv'
		else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '.csv';
		speicherndialog.filename := projekt;
	end;
	if speicherndialog.Execute then
	begin
		if pos(
		'.', speicherndialog.FileName) = 0 then speicherndialog.FileName := speicherndialog.FileName + '.csv';
		laufwerk := speicherndialog.filename;{&SB33: neu}
		if laufwerk[1] in ['A'..'Z'] then
		begin
			ergebnis := speichere_sid(td + '\csv.tmp', False);
			if fileexists(td + '\csv.tmp') then
			begin
				if datei_kopieren(td + '\csv.tmp', laufwerk) <> mrOk then
				begin
					messagedlg('Die seriellen Meﬂdaten (CSV-Format) kˆnnen nicht gespeichert werden, weil nicht gen¸gend Platz vorhanden oder der Datentr‰ger nicht beschreibbar ist!', mtError, [mbOK], 0);
					msmessdatenexportierenclick(pakmaform);
					exit;
				end;
				datei_loeschen(td + '\csv.tmp');
			end;
		end
		else ergebnis := speichere_sid(speicherndialog.FileName, False);
		if ergebnis <> id_ok then msmessdatenexportierenclick(pakmaform);
	end;
end;

procedure Tpakmaform.mlSerielleMessdatenClick(Sender: TObject);
var
	ergebnis: Byte;
	laufwerk: shortstring;
	datei: file;
	buf: array[0..255] of Char;
	pz, pz2: Integer;
begin
	ladendialog.title := 'Serielle Meﬂdaten laden';
	ladendialog.filter := 'PAKMA Meﬂdaten (*.sdt)|*.sdt|Alle Dateien (*.*)|*.*';
	ladendialog.initialdir := lade_dir;
	ladendialog.filename := '*.sdt';
	ladendialog.filterindex := 0;
	if ladendialog.Execute then
	begin
		if get_projektdateiversion(ladendialog.FileName) < 2.5 then
		{&SB7: Unterscheidung der Dateiversion}
		begin
			messagedlg('Diese Datei ist fehlerhaft.', mtInformation, [mbOK], 0);
			mlbereichsgrenzenclick(pakmaform);
		end
		else
		begin
			for pz := 1 to 4 do
			begin
				for pz2 := 1 to 8 do
				begin
					serielle_werte[pz].daten[pz2].zaehler := 0;
					serielle_werte[pz].daten[pz2].anzahl := 0;
					if serielle_werte[pz].daten[pz2].werte <> NIL then dispose(serielle_werte[pz].daten[pz2].werte);
					serielle_werte[pz].daten[pz2].werte := NIL;

					serielleMaus_werte[pz].daten[pz2].zaehler := 0;
					serielleMaus_werte[pz].daten[pz2].anzahl := 0;
					if serielleMaus_werte[pz].daten[pz2].werte <> NIL then dispose(serielleMaus_werte[pz].daten[pz2].werte);
					serielleMaus_werte[pz].daten[pz2].werte := NIL;
				end;
			end;
			laufwerk := ladendialog.FileName;{&SB33: neu}
			if laufwerk[1] in ['A'..'Z'] then
			begin
				datei_kopieren(laufwerk, td + '\smessdat.tmp');
				strpcopy(buf, td + '\smessdat.tmp');
				setfileattributes(buf, faarchive);
				if fileexists(td + '\smessdat.tmp') then
				begin
					ergebnis := lade_serielle_messdaten(td + '\smessdat.tmp');
					datei_loeschen(td + '\smessdat.tmp');
				end
				else ergebnis := id_datei_nicht_gefunden;
			end
			else ergebnis := lade_serielle_messdaten(ladendialog.FileName);
		end;
	end;
end;

procedure Tpakmaform.mlAlteserielleMessdatenaktivierenClick(
	Sender: TObject);
var
	ergebnis: Word;
	pz, pz2: Integer;
	Exists: Boolean;
begin
	if not fileexists(td + '\smestmp.alt') then Messagedlg({$ifdef fra}'There is no old serial Data available.'
			{$else}{$ifdef usa}'There is no old serial Data available.'
			{$else}'Es sind keine alten seriellen Meﬂdaten verf¸gbar.'{$endif}{$endif},
			mtInformation, [mbOK], 0)
	else
	begin
		Exists := False;
		for pz := 1 to 4 do for pz2 := 1 to 8 do if serielle_werte[pz].daten[pz2].anzahl <> 0 then Exists := True;
		if Exists then ergebnis := Messagedlg({$ifdef fra}'Do you really want to replace the current serial Data by the old one?'
				{$else}{$ifdef usa}'Do you really want to replace the current serial Data by the old one?'
				{$else}'Wollen Sie die aktuellen seriellen Meﬂdaten wirklich durch die alten ersetzen?'{$endif}{$endif},
				mtConfirmation, [mbYes, mbNo], 0)
		else ergebnis := id_yes;
		if ergebnis = id_yes then
		begin
			for pz := 1 to 4 do
			begin
				for pz2 := 1 to 8 do
				begin
					serielle_werte[pz].daten[pz2].zaehler := 0;
					serielle_werte[pz].daten[pz2].anzahl := 0;
					if serielle_werte[pz].daten[pz2].werte <> NIL then dispose(serielle_werte[pz].daten[pz2].werte);
					serielle_werte[pz].daten[pz2].werte := NIL;

					serielleMaus_werte[pz].daten[pz2].zaehler := 0;
					serielleMaus_werte[pz].daten[pz2].anzahl := 0;
					if serielleMaus_werte[pz].daten[pz2].werte <> NIL then dispose(serielleMaus_werte[pz].daten[pz2].werte);
					serielleMaus_werte[pz].daten[pz2].werte := NIL;
				end;
			end;
			lade_serielle_messdaten(td + '\smestmp.alt');
			messagedlg('Die alten seriellen Meﬂdaten wurden erfolgreich geladen.', mtInformation, [mbOK], 0);
		end;
	end;
end;

procedure Tpakmaform.bEbenenGruppeHochClick(Sender: TObject);
begin
	if EntwicklungsModus then Glob_Changed := True;
  Dec(TGEdit(Ausgaben.Items[AltTopAusgabe]).GewaehlteEbenenGruppe);
  Ebenenform.Update;
  Ebenenform.cEbenenGruppeClick(pakmaform);
end;

procedure Tpakmaform.bEbenenGruppeRunterClick(Sender: TObject);
begin
	if EntwicklungsModus then Glob_Changed := True;
  Inc(TGEdit(Ausgaben.Items[AltTopAusgabe]).GewaehlteEbenenGruppe);
	Ebenenform.Update;
	Ebenenform.cEbenenGruppeClick(pakmaform);
end;

procedure Tpakmaform.kern_autoskalieren(var msg: tmessage);
var sgGrenzen: TStringGrid;
		Daten: TBereichsgrenzenDaten;
		Zaehler: Integer;
		AltHKern: THandle;
begin
	AltHKern:= HKern;
	HKern := 0;
	Aendern_gr := True;
	sgGrenzen := TStringGrid.Create(pakmaform);
	read_datfile(nil, Daten, sgGrenzen);
	for Zaehler := 1 to sgGrenzen.RowCount do if Daten.AutoSkalierung[Zaehler] mod 128 <> 0 then AutoSkaliere(Zaehler, Daten, sgGrenzen);
	SetzeBereichsgrenzen(nil, Daten, sgGrenzen);
	Aendern_gr := False;
	HKern := AltHKern;
end;

procedure Tpakmaform.sgeschwindigkeitKeyDown(Sender: TObject;
	var Key: Word; Shift: TShiftState);
begin
	if Aendern_Gr then
	begin
		if TopAusgabe <> -1 then TGEdit(Ausgaben.Items[TopAusgabe]).FormKeyDown(Sender, Key, Shift);
		Key := 0;
	end;
end;

procedure Tpakmaform.mSkalaClick(Sender: TObject);
begin
	if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_skala;
end;

procedure Tpakmaform.StopTimerTimer(Sender: TObject);
var Msg: TMessage;
begin
	Msg.Msg := wm_pakma_endmess;
	EndMeldung(Msg);
end;

procedure Tpakmaform.mSelbstdefinierteVariableeditierenClick(
	Sender: TObject);
begin
	if bereichsgrenzen = NIL then mbereichsgrenzenclick(pakmaform);
	bereichsgrenzen.edit_var;
end;

procedure TPakmaform.Kern_MausSichtbar(var Msg: tmessage);
var CursorCounter: Longint;
begin
(*	if Msg.WParam = 1 then ShowCursor(True)
	else
	repeat
		CursorCounter := ShowCursor(False);
	until CursorCounter = -1*)
end;

procedure Tpakmaform.bAusgabefensterVorherClick(Sender: TObject);
var nr: integer;
begin
	nr := AltTopAusgabe + 1;
	TGEdit(Ausgaben.Items[nr]).Show;
	if TGEdit(Ausgaben.Items[nr]).WindowState = wsMinimized then TGEdit(Ausgaben.Items[nr]).WindowState := wsNormal;
end;

procedure Tpakmaform.bAusgabefensterNachherClick(Sender: TObject);
var nr: integer;
begin
	nr := AltTopAusgabe - 1;
	TGEdit(Ausgaben.Items[nr]).Show;
	if TGEdit(Ausgaben.Items[nr]).WindowState = wsMinimized then TGEdit(Ausgaben.Items[nr]).WindowState := wsNormal;
end;

procedure Tpakmaform.mKernprogrammErweiterungClick(Sender: TObject);
begin
if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).windowstate := wsnormal;
(*  if varwindow <> NIL then varwindow.Close;
	if bereichsgrenzen <> NIL then bereichsgrenzen.Close;*)
	if exwindow <> NIL then
	begin
		if exwindow.windowstate = wsminimized then exwindow.windowstate := wsnormal;
		exwindow.Show;
	end
	else exwindow := TeXwindow.Create(application);
end;

procedure Tpakmaform.ShowBMPDialog;
var OldLeft: Integer;
begin
	OldLeft := Left;
	Left := -2000;
	WarteAufBMPDialog := True;
	bmpDialog.Show;
	Enabled := False;
	repeat
		application.ProcessMessages;
	until not WarteAufBMPDialog;
	Enabled := True;
	Show;
	Left := OldLeft;
end;

procedure Tpakmaform.mGraphendatenimmeraktualisierenClick(Sender: TObject);
begin
	mGraphendatenimmeraktualisieren.Checked := not mGraphendatenimmeraktualisieren.Checked;
end;

procedure Tpakmaform.mProjektBemerkungeneditierenClick(Sender: TObject);
begin
	ProjektBemerkungenForm.ShowModal;
end;

procedure Tpakmaform.Kern_VideoIntervall(var Msg: tmessage);
var Zaehler: Integer;
begin
	for Zaehler := 0 to Ausgaben.Count - 1 do TGEdit(Ausgaben.Items[Zaehler]).SetzeVideoIntervall(Msg.LParam);
end;

procedure Tpakmaform.Kern_VideoFrame(var Msg: tmessage);
var
	ausgabefenster: tgedit;
	element: pelement;
begin
	if hkern <> 0 then
	begin
		ausgabefenster := tgedit(ausgaben.at(msg.wparam div 256));
		element := pelement(ausgabefenster.liste.at(msg.wparam mod 256));
		if element.typ = ed_Video then
		begin
			PVideo(element).VideoCounter := Maximum(0, Minimum(PVideo(element).cVideo.FrameCount - 1, msg.lparam));
		end
		else
		begin
			messagedlg('Der Befehl "Video_Frame" wurde f¸r das Element "' + element.Name + '" vom Ausgabefenster "' + ausgabefenster.titel + '" aufgerufen. Dies ist jedoch nur bei Videos mˆglich!',
				mtInformation, [mbOK], 0);
			bstopclick(pakmaform);
		end;
	end;
end;

procedure Tpakmaform.mLoeschen_AusgabenClick(Sender: TObject);
begin
	if topausgabe <> -1 then tgedit(ausgaben^.items[topausgabe]).loeschen;
end;

procedure Tpakmaform.mVideoClick(Sender: TObject);
begin
	if alttopausgabe <> -1 then tgedit(ausgaben^.items^[alttopausgabe]).ob_video;
end;

procedure Tpakmaform.kern_GetSeriellMausValue(var msg: tmessage);
begin
	GetSeriellMausValue(msg.wparam);
end;

procedure Tpakmaform.kern_InitSeriellMaus(var msg: tmessage);
begin
	SetSeriellMausComPort(msg.WParam);
end;

procedure Tpakmaform.kern_Vorb_SeriellMaus(var msg: tmessage);
begin
	SetSeriellMausAblage(msg.wparam, msg.lparam);
end;

procedure Tpakmaform.kern_SetSeriellMausInterval(var msg: tmessage);
begin
	SetSeriellMausInterval(msg.wparam, msg.lparam);
end;

procedure Tpakmaform.kern_InitCassy(var msg: tmessage);
begin
end;

procedure Tpakmaform.kern_SetCassyInterval(var msg: tmessage);
begin
	SetCassyInterval(msg.wparam, msg.lparam);
end;

procedure Tpakmaform.kern_Vorb_Cassy(var msg: tmessage);
begin
	SetCassyAblage(msg.LParam);
end;

procedure Tpakmaform.kern_SetCassyValue(var msg: tmessage);
begin
	SetCassyValue(msg.LParam);
end;

procedure Tpakmaform.kern_GetCassyValue(var msg: tmessage);
begin
	GetCassyValue(msg.LParam);
end;

procedure Tpakmaform.kern_Cassy_m_bereich(var msg: tmessage);
begin
	SetCassyMBereich(msg.WParam, msg.LParam);
end;

procedure Tpakmaform.mCASSYSEinstellungenClick(Sender: TObject);
begin
	CassySEinstellungenForm.ShowModal;
end;

procedure Tpakmaform.FormKeyUp(Sender: TObject; var Key: Word;
	Shift: TShiftState);
begin
	if (hkern <> 0) then
	begin
		if Entwicklungsmodus and (key = ord('E')) and (Shift = [ssCtrl, ssShift]) then
		begin
			bStop.Down := True;
			bStopClick(Self);
			mEditierenClick(Self);
		end;
	end;
end;

procedure Tpakmaform.kern_Cassy_Anzahl_Messungen(var msg: tmessage);
begin
	SetAnzahlMessungenCassy(msg.LParam);
end;

procedure Tpakmaform.kern_Cassy_Repro(var msg: tmessage);
begin
	SetReproCassy(msg.LParam = 1);
end;

procedure Tpakmaform.kern_Cassy_Trigger(var msg: tmessage);
begin
	SetTriggerCassy(msg.LParam / 1000, msg.wparam);
end;

end.



