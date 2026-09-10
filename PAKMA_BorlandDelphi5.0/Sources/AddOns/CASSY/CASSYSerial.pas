(*
Component for controlling the CASSY-S family
Compatible to Sensor-CASSY  V1.16
              Power-CASSY   V1.05
              Profi-CASSY   V1.00
              CASSY-Display V1.00
              Pocket-CASSY  V1.00
              Mobile-CASSY  V1.00

Update of CASSYs with CASSY Lab only
Update of CASSY Lab and this component at http://www.leybold-didactic.com

See CASSYSerial.pdf for detailed description
*)

unit CASSYSerial;

interface

uses Windows, Messages, SysUtils, Forms, Classes, MMSystem, Math, USBSerial;

Const
  mrAutoOffset=128;            // z.Zt. nur wirksam bei der Strommessung beim Sensor-CASSY
  mrBox  = 256+8;              // eigentlich im 100V-Bereich, wertmäßig aber im 1V-Bereich
  mrBox3 = 256+8+32;           // Box um Faktor 3.33 verstärkt
  mrBox10= 256+8+64;           // Box um Faktor 10 verstärkt
  mrBox33= 256+8+32+64;        // Box um Faktor 33.3 verstärkt
  mrBox100=256+64;             // Box um Faktor 100 verstärkt
  mrBox333=256+32+64;          // Box um Faktor 333 verstärkt
  mr100V = 8;
  mr30V  = 8+32;
  mr10V  = 8+64;               // schnelle Lösung
  mr3V   = 8+32+64;
  mr10Vb = 0;                  // langsame Alternative (sollte in ADVA und VADA richtig funktionieren)
  mr3Vb  = 32;
  mr1V   = 64;
  mr03V  = 32+64;
  mrI    = 16;
  mr3A   = mrAutoOffset+mrI;         // Stromoffset beim Sensor-CASSY immer in Ordnung halten
  mr1A   = mrAutoOffset+mrI+32;      // (ohne mrAutoOffset würde auch ohne Korrektur gemessen)
  mr03A  = mrAutoOffset+mrI+64;
  mr01A  = mrAutoOffset+mrI+32+64;

  TrigOff     = 0;
  TrigFalling = 0;
  TrigRising  = 1;
  TrigHS1     = 2;
  TrigHS2     = 4;
  TrigTG      = 6;
  TrigA       = 8;
  TrigB       = 10;
  TrigEA      = 12;
  TrigEB      = 14;
  TrigSetHS1  = 16;
  TrigSetHS2  = 32;
  TrigSetTG   = 48;
  TrigSetRelay  = 64;
  TrigAsSensor  = 64;
  TrigSetSource = 128;

  OUTPUTBUFFERSIZE = 20000;  // Output Buffer size for transmitting data
  INPUTBUFFERSIZE = 40000;   // Input Buffer size for receiving data

Type
  ECASSYError = class (Exception);
  TWatchdog = (wdOff,wdOn,wdSelfTest);
  TCASSY = (cNone,cSensor,cPower,cFun,cProfi,cDisplay,cMobile,cPocket,cNetwork,cUnkown);
  TCASSYStatus = (csOK,csIDError,csRAMError,csADError);         // <> csOK ist nur bei cNone möglich
  TReactionStatus = (rsTimeValid,rsHandWaiting,rsFootWaiting,
                     rsHandRedSignal,rsHandGreenSignal,rsHandYellowSignal,rsFootSignal);
  TOscilloscopeStatus = (osRun,osTriggerWaiting,osStopped);
  TTimerMode = (tmOff,tmCounter,tmBMW,tmRecorder,tmRecorderE,tmRecorderF,tmMCA,tmMCACo,tmRecorderUS);
  TTimerEdge = (teOff,teRising,teFalling,teBoth);
  TTimerStatus = (tsRun,tsEStopped,tsFStopped,tsStopped,tsInvalid);
  TFunctionGeneratorStatus = (fsRun,fsStopped,fsInvalid);
  TWaveForm = (wfDC,wfSin,wfSqrSym,wfSqrAsym,wfTriSym,wfTriAsym,wfUser,wfInvalid);
  TCounterMode = (cmUp,cmDown,cmOff);
  TReferencePoint = (rpBottom,rpTop);

  TOscilloscopeArray = Array [0..16383-4] Of SmallInt;  // 32 kB - 8 Bytes
  TWaveFormArray     = Array [0..7999] Of SmallInt;     // 16 kB
  TTimerRecord = Record
                   Edge : TTimerEdge;
                   Time : Double;
                 End;
  TTimerArray  = Array [0..2499] Of TTimerRecord;
  TMCAArray    = Array [0..2047] Of SmallInt;           // 4 kB
  TWaitingEvent= Procedure(Var Abort : Boolean) Of Object;
  TLoggerArray = class
  private
    FValuesValid : Packed Array [0..32767] Of Boolean;
    FStartDateTime : TDateTime;
    FTimes,
    FValues : Array [0..32767] Of Double;
    FCount  : Integer;
    FCASSY,
    FAB     : Integer;
    FSymbol,
    FUnit   : String;
    FMin,
    FMax    : Double;
    FDec    : Integer;
    Function GetTimesValid(i : Integer) : Boolean;
    Function GetValuesValid(i : Integer) : Boolean;
    Function GetTime(i : Integer) : Double;
    Function GetValue(i : Integer) : Double;
  public
    Property TimesValid[i : Integer] : Boolean read GetTimesValid;
    Property ValuesValid[i : Integer] : Boolean read GetValuesValid;
    Property Times[i : Integer] : Double read GetTime;
    Property Values[i : Integer] : Double read GetValue; default;
    Property StartDateTime : TDateTime read FStartDateTime;     // time of measurement start
    Property Count : Integer read FCount;                       // number of values measured
    Property CASSY : Integer read FCASSY;                       // index of CASSY
    Property AB : Integer read FAB;                             // 0 = input A, 1 = input B
    Property Symbol : String read FSymbol;                      // symbol of measured quantity
    Property Units : String read FUnit;                         // unit of measured quantity
    Property Min : Double read FMin;                            // minimum of measurement range
    Property Max : Double read FMax;                            // maximum of measurement range
    Property Dec : Integer read FDec;                           // number of decimal places
  end;

  TCASSYSerial = class (TCustomUSBSerial)
  private
    { Private declarations }
    Procedure AddParam(Value, Length : Integer);
    Function GetCASSY(i : Integer) : TCASSY;
    Function GetHardwareVersion(i : Integer) : Integer;
    Function GetFirmwareVersion(i : Integer) : Integer;
    Function GetSerialNumber(i : Integer) : Integer;
    Function GetROMVersion(i : Integer) : Integer;
    Procedure SetUserData(i,j,data : Integer);
    Function GetUserData(i,j : Integer) : Integer;
    Function GetHSTG(i : Integer) : Integer;
    Procedure SetHSTG(i,HSTG : Integer);
    Function GetSlaveAddress(i : Integer) : Integer;
    Procedure SetSlaveAddress(i,Addr : Integer);
    Function GetSlaveActive(i : Integer) : Boolean;
    Function GetDisplayTime : TDateTime;
    Procedure SetDisplayTime(Value : TDateTime);
    Function GetSensorBox(i,AB : Integer) : Integer;
    Function GetADC(i,ABXY,Range : Integer) : Integer;
    Function GetDAC(i,XY,Range : Integer) : Integer;
    Procedure SetDAC(i,XY,Range,Value : Integer);
    Function GetInput(i,AB,Range : Integer) : Double;
    Function GetOutput(i,XY,Range : Integer) : Double;
    Procedure SetOutput(i,XY,Range : Integer; Value : Double);
    Function GetReactionInput(i,AB : Integer) : Double;
    Function GetPulseInput(i,AB : Integer) : Double;
    Function GetClimateHumidity(i,AB : Integer) : Double;
    Function GetClimateTemperature(i,AB : Integer) : Double;
    Function GetMinInput(i,ABXY,Range : Integer) : Double;
    Function GetMaxInput(i,ABXY,Range : Integer) : Double;
    Function GetMeanInput(i,ABXY,Range : Integer) : Double;
    Function GetRMSInput(i,ABXY,Range : Integer) : Double;
    Function GetCosPhiInput(i,ABXY,RangeA,RangeB : Integer) : Double;
    Function GetPhiInput(i,ABXY,RangeA,RangeB : Integer) : Double;
    Procedure SetMeanTime(Value : Double);
    Function GetRelay(i : Integer) : Boolean;
    Procedure SetRelay(i : Integer; b : Boolean);
    Function GetSource(i : Integer) : Double;
    Procedure SetSource(i : Integer; r : Double);
    Function GetMinLimit(i,XY,Range : Integer) : Double;
    Procedure SetMinLimit(i,XY,Range : Integer; Value : Double);
    Function GetMaxLimit(i,XY,Range : Integer) : Double;
    Procedure SetMaxLimit(i,XY,Range : Integer; Value : Double);
    Procedure SetMinMaxLimits(i,XY,Min,Max : Integer);
    Function GetOscilloscopeCounter(i : Integer) : Integer;
    Function GetTimerInput(i,AB,EF : Integer) : Boolean;
    Function GetTimerBMWTime(i,AB : Integer) : Double;
    Function GetTimerBMWPosition(i,AB : Integer) : Double;
    Function GetTimerCounterRemainingTime(i,AB : Integer) : Double;
    Function GetTimerCounterCounter(i,AB : Integer) : Cardinal;
    Function GetTimerRecorderTime(i,AB : Integer) : Double;
    Function GetTimerRecorderCounter(i,AB,EF : Integer) : Integer;
    Function GetFunctionGeneratorCounter(i : Integer) : Integer;
    Function GetBitInput(i,Bit : Integer) : Boolean;
    Function GetBitOutput(i,Bit : Integer) : Boolean;
    Procedure SetBitOutput(i,Bit : Integer; Value : Boolean);
    Function GetDigInput(i : Integer) : Integer;
    Function GetDigOutput(i : Integer) : Integer;
    Procedure SetDigOutput(i,Value : Integer);
    Function GetCounterMode(i,Bit : Integer) : TCounterMode;
    Procedure SetCounterMode(i,Bit : Integer; Mode : TCounterMode);
    Function GetCounterDelay(i : Integer) : Integer;
    Procedure SetCounterDelay(i,Delay : Integer);
    Function GetCounter(i,Bit : Integer) : Integer;
    Procedure SetCounter(i,Bit,Value : Integer);
    Function GetReferencePoint(i : Integer) : TReferencePoint;
    Procedure SetReferencePoint(i : Integer; ReferencePoint : TReferencePoint);
    Function GetStepperDelay(i : Integer) : Integer;
    Procedure SetStepperDelay(i,Delay : Integer);
    Function GetPhysPosition(i : Integer) : TPoint;
    Function GetPosition(i : Integer) : TPoint;
    Procedure SetPosition(i : Integer; Pos : TPoint);
  protected
    FSmartTimeout,
    FOverRange,
    FUnderRange         : Boolean;
    FCASSYStatus        : TCASSYStatus;
    FReactionStatus     : TReactionStatus;
    FOscilloscopeStatus : TOscilloscopeStatus;
    FTimerStatus        : TTimerStatus;
    FFunctionGeneratorStatus : TFunctionGeneratorStatus;
    FCASSYs             : Array [1..8] Of TCASSY;       // wenn Änderung bemerkt wird, dann
    FSensorBoxes        : Array [1..8,0..1] Of Integer; // in beiden Fällen FOnConfigChanged aufrufen
    FRelays             : Array [1..8] Of Boolean;
    FSources            : Array [1..8] Of Double;
    FMinLimits,
    FMaxLimits          : Array [1..8,0..1] Of Integer;
    FMeanTime           : Double;
    FDigOutputs         : Array [1..8] Of Integer;
    FCounterModes       : Array [1..8,0..7] Of TCounterMode;
    FCounterDelays      : Array [1..8] Of Integer;
    FReferencePoints    : Array [1..8] Of TReferencePoint;
    FStepperDelays      : Array [1..8] Of Integer;
    FOnConfigChanged    : TNotifyEvent;
    FOnWaiting          : TWaitingEvent;
    OutputBufferLength  : Integer;
    OutputBuffer        : Array [0..OUTPUTBUFFERSIZE-1] Of Char;
    InputBuffer         : Array [0..INPUTBUFFERSIZE-1] Of Char;
    Function SendCommand(i,Command,AnswerSize : Word) : Boolean; Virtual;
    Function GetByteParam(i : Integer) : Byte;
    Function GetIntParam(i : Integer) : SmallInt;
    Function GetWordParam(i : Integer) : Word;
    Function GetLongParam(i : Integer) : LongInt;
    Function GetCardinalParam(i : Integer) : Cardinal;
    Procedure AddCharParam(Value : Integer);
    Procedure AddIntParam(Value : Integer);
    Procedure AddLongParam(Value : Integer);
  public
    { Public declarations }
    OscilloscopeArray : TOscilloscopeArray;
    TimerArray        : TTimerArray;
    MCAArray          : TMCAArray;
    WaveFormArray     : TWaveFormArray;
    LoggerArray       : TLoggerArray;

    Constructor Create(AOwner : TComponent); Override;
    Destructor Destroy; Override;

    Function AutoTestDevice : Boolean; Override;

    Function ADVA(AD, Range : Integer) : Double;
    Function VADA(Value : Double; Range : Integer) : Integer;

    Procedure ResetCASSY(i : Integer);         // i=0 resets all CASSYs
    Procedure SetWatchdog(i : Integer; Watchdog : TWatchdog);
    Procedure EraseUserData(i,j : Integer);

    Procedure GetECGInputs(i,AB : Integer; Var U1,U2,U3 : Double);
    Procedure SendSerialSensorData(i,AB,Bits,Data : Integer);

    Procedure ResetOscilloscope(i : Integer; dt : Double; n,Trigger,TriggerValue : Integer);
    Procedure StartOscilloscope(i : Integer);  // i=0 starts all oscilloscopes simultaneously
    Procedure StopOscilloscope(i : Integer);   // i=0 stops all oscilloscopes simultaneously
    Function FillOscilloscopeArray(i,ABXY : Integer; Start,Count,Delta : Integer) : Integer;

    Procedure ResetTimer(i,AB : Integer; TimerMode : TTimerMode; Run : Boolean;
                         GateTime : Double; n : Integer; EEdge,FEdge : TTimerEdge);
    Procedure ResetMCACoTimer(i,AB : Integer; E1,E2, dt1,dt2 : Integer);
    Procedure SyncTimer(i : Integer; SyncRelay,SyncSource : Boolean);
    Procedure StartTimer(i : Integer);         // i=0 starts all timers simultaneously
    Procedure StopTimer(i : Integer);          // i=0 stops all timers simultaneously
    Procedure GetTimerCounter(i,AB : Integer; Var RemainingTime : Double;
                                              Var n : Cardinal);
    Procedure GetTimerRecorder(i,AB : Integer; Var Time : Double; Var nE,nF : Integer);
    Procedure GetTimerBMW(i,AB : Integer; Var Time,Position : Double);
    Function FillTimerArray(i,AB,EF : Integer; Start,Count : Integer) : Integer;
    Function FillMCAArray(i,AB : Integer; Start,Count,Delta,Sum : Integer) : Integer;

    Procedure InitFunctionGenerator(i : Integer; WaveForm : TWaveForm; f : Double; a,offset,ratio : Integer);
    Function SendWaveFormArray(i : Integer; Count : Integer) : Integer;
    Procedure StartFunctionGenerator(i : Integer);   // i=0 starts all function generators simultaneously
    Procedure StopFunctionGenerator(i : Integer);    // i=0 stops all functin generators simultaneously

    Procedure MoveToRelativePosition(i : Integer; RelPos : TPoint);

    Function FillLoggerArray(i : Integer) : Integer; // i = Logger Column

    // OverRange gültig nach ADCs,Inputs,Min/Max/Mean/RMS
    Property OverRange : Boolean read FOverRange;
    // UnderRange gültig nach ADCs,Inputs,Min/Max/Mean
    Property UnderRange : Boolean read FUnderRange;
    // CASSYStatus gültig nach CASSYs
    Property CASSYStatus : TCASSYStatus read FCASSYStatus;
    // ReactionStatus gültig nach ReactionInputs
    Property ReactionStatus : TReactionStatus read FReactionStatus;
    // OscilloscopeStatus gültig nach OscilloscopeCounter und FillOscilloscopeArray
    Property OscilloscopeStatus : TOscilloscopeStatus read FOscilloscopeStatus;
    // TimerStatus gültig nach TimerCounter/BMW/Recorder und FillTimerArray
    Property TimerStatus : TTimerStatus read FTimerStatus;
    // FunctionGeneratorStatus gültig nach FunctionGeneratorCounter
    Property FunctionGeneratorStatus : TFunctionGeneratorStatus read FFunctionGeneratorStatus;
    Property CASSYs[i : Integer] : TCASSY read GetCASSY;
    Property HardwareVersions[i : Integer] : Integer read GetHardwareVersion;
    Property FirmwareVersions[i : Integer] : Integer read GetFirmwareVersion;
    Property SerialNumbers[i : Integer] : Integer read GetSerialNumber;
    Property ROMVersions[i : Integer] : Integer read GetROMVersion;
    Property UserData[i,j : Integer] : Integer read GetUserData write SetUserData;
    Property HSTG[i : Integer] : Integer read GetHSTG write SetHSTG;  // Prüfroutine
    Property SlaveAddresses[i : Integer] : Integer read GetSlaveAddress write SetSlaveAddress;
    Property SlaveActive[i : Integer] : Boolean read GetSlaveActive;
    Property DisplayTime : TDateTime read GetDisplayTime write SetDisplayTime;
    Property SensorBoxes[i,AB : Integer] : Integer read GetSensorBox;
    Property ADCs[i,ABXY,Range : Integer] : Integer read GetADC;
    Property DACs[i,XY,Range : Integer] : Integer read GetDAC write SetDAC;
    Property Inputs[i,ABXY,Range : Integer] : Double read GetInput;
    // Range muß bei Power-CASSY mr10V bzw. mr1A sein
    // damit wird auch zwischen Strom- und Spannungsquelle umgeschaltet
    Property Outputs[i,XY,Range : Integer] : Double read GetOutput write SetOutput;
    Property MinLimits[i,XY,Range : Integer] : Double read GetMinLimit write SetMinLimit;
    Property MaxLimits[i,XY,Range : Integer] : Double read GetMaxLimit write SetMaxLimit;
    Property ReactionInputs[i,AB : Integer] : Double read GetReactionInput;  // Zeit mit Reaktionstest-Box
    Property PulseInputs[i,AB : Integer] : Double read GetPulseInput;        // Zeit mit Puls-Box
    Property ClimateHumidities[i,AB : Integer] : Double read GetClimateHumidity;        // rH mit Feuchtesensor an Klima-Box
    Property ClimateTemperatures[i,AB : Integer] : Double read GetClimateTemperature;   // T mit Feuchtesensor an Klima-Box
    Property MinInputs[i,ABXY,Range : Integer] : Double read GetMinInput;
    Property MaxInputs[i,ABXY,Range : Integer] : Double read GetMaxInput;
    Property MeanInputs[i,ABXY,Range : Integer] : Double read GetMeanInput;
    Property RMSInputs[i,ABXY,Range : Integer] : Double read GetRMSInput;
    Property CosPhiInputs[i,ABXY,RangeA,RangeB : Integer] : Double read GetCosPhiInput;
    Property PhiInputs[i,ABXY,RangeA,RangeB : Integer] : Double read GetPhiInput;
    Property MeanTime : Double read FMeanTime write SetMeanTime;
    Property Relays[i : Integer] : Boolean read GetRelay write SetRelay;
    Property Sources[i : Integer] : Double read GetSource write SetSource;
    Property OscilloscopeCounter[i : Integer] : Integer read GetOscilloscopeCounter;
    Property TimerInputs[i,AB,EF : Integer] : Boolean read GetTimerInput;
    Property TimerCounterRemainingTimes[i,AB : Integer] : Double read GetTimerCounterRemainingTime;  // tmCounter,tmMCA
    Property TimerCounterCounters[i,AB : Integer] : Cardinal read GetTimerCounterCounter;            // tmCounter,tmMCA
    Property TimerBMWTimes[i,AB : Integer] : Double read GetTimerBMWTime;                            // tmBMW
    Property TimerBMWPositions[i,AB : Integer] : Double read GetTimerBMWPosition;                    // tmBMW
    Property TimerRecorderTimes[i,AB : Integer] : Double read GetTimerRecorderTime;                  // tmRecorderX
    Property TimerRecorderCounters[i,AB,EF : Integer] : Integer read GetTimerRecorderCounter;        // tmRecorderX
    Property FunctionGeneratorCounter[i : Integer] : Integer read GetFunctionGeneratorCounter;
    Property BitInputs[i,Bit : Integer] : Boolean read GetBitInput;
    Property BitOutputs[i,Bit : Integer] : Boolean read GetBitOutput write SetBitOutput;
    Property DigInputs[i : Integer] : Integer read GetDigInput;
    Property DigOutputs[i : Integer] : Integer read GetDigOutput write SetDigOutput;
    Property CounterModes[i,Bit : Integer] : TCounterMode read GetCounterMode write SetCounterMode;
    Property CounterDelays[i : Integer] : Integer read GetCounterDelay write SetCounterDelay;
    Property Counters[i,Bit : Integer] : Integer read GetCounter write SetCounter;
    Property ReferencePoints[i : Integer] : TReferencePoint read GetReferencePoint write SetReferencePoint;
    Property StepperDelays[i : Integer] : Integer read GetStepperDelay write SetStepperDelay;
    Property PhysPositions[i : Integer] : TPoint read GetPhysPosition;
    Property Positions[i : Integer] : TPoint read GetPosition write SetPosition;
  published
    { Published declarations }
    Property AutoPort;
    Property CommPort;
    Property USB;
    Property DLLName;
    Property OnDevNodesChanged;
    Property SmartTimeout : Boolean read FSmartTimeout write FSmartTimeout default False;
    Property OnConfigChanged : TNotifyEvent read FOnConfigChanged write FOnConfigChanged;
    Property OnWaiting : TWaitingEvent read FOnWaiting write FOnWaiting;
  end;

procedure Register;


implementation


Constructor TCASSYSerial.Create(AOwner : TComponent);
Var i,j : Integer;
Begin
  Inherited Create(AOwner);
  FullDuplex:=False;
  Baudrate:=38400;
  PID:=PID_CASSY;
  DLLName:='CASSY.DLL';     // Pocket-CASSY and Mobile-CASSY support
  FSmartTimeout:=False;
  FOverRange:=False;
  FUnderRange:=False;
  FReactionStatus:=rsTimeValid;
  FOscilloscopeStatus:=osStopped;
  FTimerStatus:=tsStopped;
  FFunctionGeneratorStatus:=fsStopped;
  FMeanTime:=0.1;
  For i:=1 To 8 Do
  Begin
    FCASSYs[i]:=cNone;
    FSensorBoxes[i,0]:=0;
    FSensorBoxes[i,1]:=0;
    FRelays[i]:=False;
    FSources[i]:=1;
    FMinLimits[i,0]:=-2048;
    FMinLimits[i,1]:=-2048;
    FMaxLimits[i,0]:=+2047;
    FMaxLimits[i,1]:=+2047;
    FDigOutputs[i]:=0;
    For j:=0 To 7 Do
      FCounterModes[i,j]:=cmOff;
    FCounterDelays[i]:=50;
    FReferencePoints[i]:=rpBottom;
    FStepperDelays[i]:=50;
  End;
  OutputBufferLength:=0;
  FOnConfigChanged:=Nil;
  FOnWaiting:=Nil;
  LoggerArray:=TLoggerArray.Create;
End;

Destructor TCASSYSerial.Destroy;
Begin
  LoggerArray.Free;
  Inherited Destroy;
End;

Function TCASSYSerial.AutoTestDevice : Boolean;
Begin
  Result:=Open And (CASSYs[1] <> cNone) Or (CASSYStatus <> csOK);
End;

Function TCASSYSerial.SendCommand(i,Command,AnswerSize : Word) : Boolean;
Const Codes : Array [0..8] Of Char = (#0,#$FF,#$FE,#$FC,#$F8,#$F0,#$E0,#$C0,#$80);
Var j,
    NewRead,
    NumberOfBytesRead,
    StartTime,
    MaxTime       : DWORD;
    Abort,
    TimeOut       : Boolean;
    CommandLength : Integer;
Begin
  Result:=False;
  FOverRange:=False;
  FUnderRange:=False;
  CommandLength:=OutputBufferLength;
  OutputBufferLength:=0;
  If Open And (i >= 0) And (i <= 8) Then
  Begin
    // bei SmartTimeout nur Reset oder GetCASSY/GetHardwareVersion erlauben sowie bekannte CASSY/Command-Kombinationen
    If SmartTimeOut And (i > 0) Then
      Case Command Of
         2..15 : If FCASSYs[i] = cNone Then Exit;
        16..19,
        22..24,
        26..31 : If (FCASSYs[i] <> cSensor) And (FCASSYs[i] <> cPower) And
                    (FCASSYs[i] <> cFun) And (FCASSYs[i] <> cProfi) And
                    (FCASSYs[i] <> cMobile) And (FCASSYs[i] <> cPocket) Then Exit;
        20,21,25,
        32..47,
        60..61 : If (FCASSYs[i] <> cSensor) And (FCASSYs[i] <> cMobile) And
                    (FCASSYs[i] <> cPocket) Then Exit;
        48..54 : If (FCASSYs[i] <> cPower) And (FCASSYs[i] <> cFun) And
                    (FCASSYs[i] <> cProfi) Then Exit;
        64..65,
        80..83,
        96..99,
       102..104,
       110..111: If (FCASSYs[i] <> cFun) And (FCASSYs[i] <> cProfi) Then Exit;
        84..93 : If FCASSYs[i] <> cFun Then Exit;
      End;

    MoveMemory(OutputBuffer+3,OutputBuffer+0,CommandLength);
    OutputBuffer[0]:=#27;
    OutputBuffer[1]:=Codes[i];
    OutputBuffer[2]:=Chr(Command);
    Inc(CommandLength,3);
    j:=2;
    Repeat
      If OutputBuffer[j] = #27 Then
      Begin
        MoveMemory(OutputBuffer+j+1,OutputBuffer+j,CommandLength-j);  // double ESC
        Inc(CommandLength);
        Inc(j);
      End;
      Inc(j);
    Until j >= CommandLength;

    Write(OutputBuffer,CommandLength);

    NumberOfBytesRead:=0;
    If (i > 0) And (Command > 0) And (Command <> 13) Then
      Inc(AnswerSize)            // dann 1 Byte für 0 oder 1 als erstes Ergebnisbyte addieren
    Else
    Begin
      Sleep(25);                 // 25 ms Zeit für Reset oder Start/Stop der autonomen Messung
      Result:=True;              // fertig
      Exit;
    End;
    StartTime:=TimeGetTime;
    TimeOut:=False;
    Case Command Of
      3,4,
      15 : MaxTime:=4000;        // bei Flash-Lösch-Routinen mehr Zeit erlauben
      10,
      11,
      45,
      46:  MaxTime:=200;         // CASSY-Display und SendSerialSensorData mehr Zeit
      50 : MaxTime:=1000;        // Power-CASSY mehr Zeit für FGInit
      88,92,
      93 : MaxTime:=100000;      // Linien können lange dauern und können über OnWaiting abgebrochen werden
      Else MaxTime:=100;         // sonst max. 100 ms auf Antwort warten
    End;
    If USB And (ConnectedPID = PID_MOBILECASSY) Then
      MaxTime:=2*MaxTime;        // Mobile-CASSY ist etwas langsamer
    While NumberOfBytesRead < AnswerSize Do
    Begin
      // maximal AnswerSize Zeichen lesen, damit Oszilloskop-Daten noch im Buffer bzw. OverflowBuffer bleiben
      NewRead:=Read(InputBuffer[NumberOfBytesRead],AnswerSize-NumberOfBytesRead);
      If NewRead > 0 Then
      Begin
        Inc(NumberOfBytesRead,NewRead);
        StartTime:=TimeGetTime;  // wieder gleiche Zeit auf nächstes Zeichen warten
        TimeOut:=False;
      End
      Else
      Begin
        If Assigned(OnWaiting) Then
        Begin
          Abort:=False;
          OnWaiting(Abort);
          If Abort Then
            Exit;
        End;
        If TimeGetTime-StartTime > MaxTime Then
          If TimeOut Then
            Exit
          Else
            TimeOut:=True;
      End;
      If (NumberOfBytesRead > 0) And (InputBuffer[0] = #0) Then
        Exit;                    // Fehler, das erste Antwortbyte darf nicht Null sein
    End;
    // kein TimeOut, da bei Fehler oder TimeOut sowieso schon Exit
    FOverRange:=InputBuffer[0]=#2;                // OverRange und UnderRange wird
    FUnderRange:=InputBuffer[0]=#3;               // im ersten Byte übertragen
    Result:=True;
  End;
End;


Function TCASSYSerial.GetByteParam(i : Integer) : Byte;
Begin
  Result:=Ord(InputBuffer[i]);
End;

Function TCASSYSerial.GetIntParam(i : Integer) : SmallInt;
Var W : Record Case Boolean Of
          False : (a : Array [0..1] Of Char);
          True  : (b : SmallInt);
        End;
Begin
  W.a[0]:=InputBuffer[i+1];
  W.a[1]:=InputBuffer[i];
  Result:=W.b;
End;

Function TCASSYSerial.GetWordParam(i : Integer) : Word;
Var W : Record Case Boolean Of
          False : (a : Array [0..1] Of Char);
          True  : (b : Word);
        End;
Begin
  W.a[0]:=InputBuffer[i+1];
  W.a[1]:=InputBuffer[i];
  Result:=W.b;
End;

Function TCASSYSerial.GetLongParam(i : Integer) : LongInt;
Var W : Record Case Boolean Of
          False : (a : Array [0..3] Of Char);
          True  : (b : LongInt);
        End;
Begin
  W.a[0]:=InputBuffer[i+3];
  W.a[1]:=InputBuffer[i+2];
  W.a[2]:=InputBuffer[i+1];
  W.a[3]:=InputBuffer[i];
  Result:=W.b;
End;

Function TCASSYSerial.GetCardinalParam(i : Integer) : Cardinal;
Var W : Record Case Boolean Of
          False : (a : Array [0..3] Of Char);
          True  : (b : Cardinal);
        End;
Begin
  W.a[0]:=InputBuffer[i+3];
  W.a[1]:=InputBuffer[i+2];
  W.a[2]:=InputBuffer[i+1];
  W.a[3]:=InputBuffer[i];
  Result:=W.b;
End;


Procedure TCASSYSerial.AddParam(Value, Length : Integer);
Var i : Integer;
Begin
  Inc(OutputBufferLength,Length);
  For i:=1 To Length Do
  Begin
    OutputBuffer[OutputBufferLength-i]:=Chr(Value And 255);
    Value:=Value ShR 8;
  End;
End;

Procedure TCASSYSerial.AddCharParam(Value : Integer);
Begin
  AddParam(Value,1);
End;

Procedure TCASSYSerial.AddIntParam(Value : Integer);
Begin
  AddParam(Value,2);
End;

Procedure TCASSYSerial.AddLongParam(Value : Integer);
Begin
  AddParam(Value,4);
End;


(****************************************************************************
*                            allgemeine Routinen                            *
****************************************************************************)


Procedure TCASSYSerial.ResetCASSY(i : Integer);
Begin
  SendCommand(i,0,0);
  Sleep(250);                  // warten bis Reset wirklich fertig
End;

Procedure TCASSYSerial.SetWatchdog(i : Integer; Watchdog : TWatchdog);
Begin
  AddCharParam(Ord(Watchdog));
  SendCommand(i,13,0);
  If WatchDog = wdOff Then
    Sleep(250);                // warten bis Watchdog wirklich aus
End;

Function TCASSYSerial.GetCASSY(i : Integer) : TCASSY;
Var j : Integer;
Begin
  Result:=cNone;
  FCASSYStatus:=csOK;
  If SendCommand(i,1,2) Then
    Case GetByteParam(1) Of
       1  : Result:=cSensor;
       2  : Result:=cPower;
       7  : Result:=cProfi;
       11 : Result:=cDisplay;
       12 : Result:=cMobile;
       13 : Result:=cPocket;
       64 : Result:=cNetwork;
      128..
      255 : FCASSYStatus:=TCASSYStatus(256-GetByteParam(1));
      Else Result:=cUnkown;
    End;
  If (Result <> FCASSYs[i]) Or
     (FCASSYStatus <> csOK) Then  // OnConfigChanged bei Fehler immer aufrufen
  Begin
    FCASSYs[i]:=Result;
    Try
      Case FCASSYs[i] Of
        cNone    : ;
        cDisplay : ;
        cSensor  : Begin
                     //ResetCASSY(i);   dauert länger (250 ms)
                     StopOscilloscope(i);
                     ResetTimer(i,0,tmOff,False,0,0,teOff,teOff);
                     ResetTimer(i,1,tmOff,False,0,0,teOff,teOff);  // definierter Anfangszustand
                     MeanTime:=MeanTime;
                     Relays[i]:=Relays[i];
                     Sources[i]:=Sources[i];
                   End;
        cPower   : Begin
                     //ResetCASSY(i);   dauert länger (250 ms)
                     StopOscilloscope(i);
                     SetMinMaxLimits(i,0,FMinLimits[i,0],FMaxLimits[i,0]);
                     InitFunctionGenerator(i,wfInvalid,0,0,0,0);
                   End;
        cFun:      Begin
                     //ResetCASSY(i);   dauert länger (250 ms)
                     DigOutputs[i]:=DigOutputs[i];
                     StopOscilloscope(i);
                     SetMinMaxLimits(i,0,FMinLimits[i,0],FMaxLimits[i,0]);
                     InitFunctionGenerator(i,wfInvalid,0,0,0,0);
                     For j:=0 To 7 Do
                       CounterModes[i,j]:=CounterModes[i,j];
                     CounterDelays[i]:=CounterDelays[i];
                     ReferencePoints[i]:=ReferencePoints[i];
                     StepperDelays[i]:=StepperDelays[i];
                   End;
        cProfi:    Begin
                     //ResetCASSY(i);   dauert länger (250 ms)
                     DigOutputs[i]:=DigOutputs[i];
                     StopOscilloscope(i);
                     SetMinMaxLimits(i,0,FMinLimits[i,0],FMaxLimits[i,0]);
                     SetMinMaxLimits(i,1,FMinLimits[i,1],FMaxLimits[i,1]);
                     InitFunctionGenerator(i,wfInvalid,0,0,0,0);
                   End;
        cMobile  : Begin
                     //ResetCASSY(i);   dauert länger (250 ms)
                     ResetTimer(i,0,tmOff,False,0,0,teOff,teOff);
                     MeanTime:=MeanTime;
                   End;
        cPocket:   Begin
                     ResetCASSY(i);    // geht am schnellsten
                   End;
      End;
    Except
    End;
    If Assigned(FOnConfigChanged) Then
      FOnConfigChanged(Self);
  End;
End;

Function TCASSYSerial.GetHardwareVersion(i : Integer) : Integer;
Begin
  If SendCommand(i,1,2) Then
    Result:=GetByteParam(2)
  Else
    Result:=-1;   // ungültige Hardware
End;

Function TCASSYSerial.GetFirmwareVersion(i : Integer) : Integer;
Begin
  If SendCommand(i,2,2) Then
    Result:=GetIntParam(1)
  Else
    Result:=-1;   // ungültiges EEPROM oder Bootstrap oder kein CASSY
End;


Function TCASSYSerial.GetSerialNumber(i : Integer) : Integer;
Begin
  AddIntParam(-1);
  If SendCommand(i,6,4) Then
    Result:=GetLongParam(1)
  Else
    Raise ECASSYError.Create('Error reading serial number of CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetROMVersion(i : Integer) : Integer;
Begin
  AddIntParam(-2);
  If SendCommand(i,6,4) Then
    Result:=GetLongParam(1)
  Else
    Raise ECASSYError.Create('Error reading ROM version of CASSY '+IntToStr(i));
End;


Procedure TCASSYSerial.EraseUserData(i,j : Integer);
Begin
  AddIntParam(4*j);
  If Not SendCommand(i,4,0) Then
    Raise ECASSYError.Create('Error erasing user data of CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.SetUserData(i,j,data : Integer);
Begin
  AddIntParam(4*j);
  AddLongParam(data);
  If Not SendCommand(i,5,0) Then
    Raise ECASSYError.Create('Error flashing user data of CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetUserData(i,j : Integer) : Integer;
Begin
  AddIntParam(4*j);
  If SendCommand(i,6,4) Then
    Result:=GetLongParam(1)
  Else
    Raise ECASSYError.Create('Error reading user data of CASSY '+IntToStr(i));
End;


Function TCASSYSerial.GetHSTG(i : Integer) : Integer;
Begin
  If SendCommand(i,8,1) Then
    Result:=GetByteParam(1)
  Else
    Raise ECASSYError.Create('Error reading HSTG in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.SetHSTG(i,HSTG : Integer);
Begin
  AddCharParam(HSTG);
  If Not SendCommand(i,9,0) Then
    Raise ECASSYError.Create('Error writing HSTG in CASSY '+IntToStr(i));
End;



(****************************************************************************
*                              AD / DA - Routinen                           *
****************************************************************************)

Function TCASSYSerial.GetSensorBox(i,AB : Integer) : Integer;
Begin
  Result:=0;
  If SendCommand(i,16+(AB And 1),1) Then
    If GetByteParam(1) < 255 Then
    Begin
      Result:=524030+(GetByteParam(1) And $3F);
      If (GetByteParam(1) And $C0) <> 0 Then
        Result:=10*Result+(GetByteParam(1) And $80) ShR 7(* F *)+(GetByteParam(1) And $40) ShR 5(* 2*E *);
    End;
  If Result <> FSensorBoxes[i,AB] Then
  Begin
    FSensorBoxes[i,AB]:=Result;
    If Assigned(FOnConfigChanged) Then
      FOnConfigChanged(Self);
  End;
End;


Function TCASSYSerial.ADVA(AD,Range : Integer) : Double;
Begin
  Result:=AD;
  Case Range And Not mrAutoOffset And Not 7 Of    // AutoOffset und Sensorbox-Bereiche nicht berücksichtigen
    Not mrAutoOffset And mrBox,
    Not mrAutoOffset And mrBox3,
    Not mrAutoOffset And mrBox10,
    Not mrAutoOffset And mrBox33,
    Not mrAutoOffset And mrBox100,
    Not mrAutoOffset And mrBox333 : Result:=AD/2000;
    Not mrAutoOffset And mr100V   : Result:=AD/2000*100;
    Not mrAutoOffset And mr30V    : Result:=AD/2000*30;
    Not mrAutoOffset And mr10V,
    Not mrAutoOffset And mr10Vb   : Result:=AD/2000*10;
    Not mrAutoOffset And mr3V,
    Not mrAutoOffset And mr3Vb    : Result:=AD/2000*3;
    Not mrAutoOffset And mr1V     : Result:=AD/2000*1;
    Not mrAutoOffset And mr03V    : Result:=AD/2000*0.3;
    Not mrAutoOffset And mr3A     : Result:=AD/2000*3;
    Not mrAutoOffset And mr1A     : Result:=AD/2000*1;
    Not mrAutoOffset And mr03A    : Result:=AD/2000*0.3;
    Not mrAutoOffset And mr01A    : Result:=AD/2000*0.1;
  End;
End;

Function TCASSYSerial.VADA(Value : Double; Range : Integer) : Integer;
Begin
  Result:=Round(Value);
  Case Range And Not mrAutoOffset And Not 7 Of    // AutoOffset und Sensorbox-Bereiche nicht berücksichtigen
    Not mrAutoOffset And mrBox,
    Not mrAutoOffset And mrBox3,
    Not mrAutoOffset And mrBox10,
    Not mrAutoOffset And mrBox33,
    Not mrAutoOffset And mrBox100,
    Not mrAutoOffset And mrBox333 : Result:=Round(Value*2000);
    Not mrAutoOffset And mr100V   : Result:=Round(Value*2000/100);
    Not mrAutoOffset And mr30V    : Result:=Round(Value*2000/30);
    Not mrAutoOffset And mr10V,
    Not mrAutoOffset And mr10Vb   : Result:=Round(Value*2000/10);
    Not mrAutoOffset And mr3V,
    Not mrAutoOffset And mr3Vb    : Result:=Round(Value*2000/3);
    Not mrAutoOffset And mr1V     : Result:=Round(Value*2000/1);
    Not mrAutoOffset And mr03V    : Result:=Round(Value*2000/0.3);
    Not mrAutoOffset And mr3A     : Result:=Round(Value*2000/3);
    Not mrAutoOffset And mr1A     : Result:=Round(Value*2000/1);
    Not mrAutoOffset And mr03A    : Result:=Round(Value*2000/0.3);
    Not mrAutoOffset And mr01A    : Result:=Round(Value*2000/0.1);
  End;
End;

Function TCASSYSerial.GetADC(i,ABXY,Range : Integer) : Integer;
Begin
  AddCharParam(Range);
  If SendCommand(i,18+(ABXY And 1)+40*(ABXY And 2),2) Then // 0/1/2/3 --> 18/19/98/99
    Result:=GetIntParam(1)
  Else
    Raise ECASSYError.Create('Invalid input '+Char(65+ABXY)+IntToStr(i));
End;

Function TCASSYSerial.GetDAC(i,XY,Range : Integer) : Integer;
Begin
  If FCASSYs[i] = cProfi Then
    Result:=ADCs[i,XY Or 2,Range] // liest nur das Schattenregister im Profi-CASSY
  Else
    Result:=ADCs[i,XY,Range];     // liest nur das Schattenregister im Power-CASSY
End;

Procedure TCASSYSerial.SetDAC(i,XY,Range,Value : Integer);
Begin
  AddCharParam(Range);
  AddIntParam(Value);
  If Not SendCommand(i,48+16*(XY And 1),0) Then
    Raise ECASSYError.Create('Invalid output '+Char(88+XY)+IntToStr(i));
End;

Function TCASSYSerial.GetInput(i,AB,Range : Integer) : Double;
Begin
  Result:=ADVA(ADCs[i,AB,Range],Range);
End;

Function TCASSYSerial.GetOutput(i,XY,Range : Integer) : Double;
Begin
  Result:=ADVA(DACs[i,XY,Range],Range);
End;

Procedure TCASSYSerial.SetOutput(i,XY,Range : Integer; Value : Double);
Begin
  DACs[i,XY,Range]:=VADA(Value,Range);
End;

Function TCASSYSerial.GetReactionInput(i,AB : Integer) : Double;
Begin
  AddCharParam(16);
  If SendCommand(i,20+(AB And 1),5) Then
  Begin
    FReactionStatus:=TReactionStatus(GetByteParam(1));
    Result:=GetCardinalParam(2)/4000000.0;
  End
  Else
    Raise ECASSYError.Create('Invalid pulse measurement at input '+Char(65+AB)+IntToStr(i));
End;

Function TCASSYSerial.GetPulseInput(i,AB : Integer) : Double;
Begin
  AddCharParam(17);
  If SendCommand(i,20+(AB And 1),4) Then
  Begin
    Result:=GetCardinalParam(1)/4000000.0;
    If Result <> 0 Then
      Result:=60/Result;
  End
  Else
    Raise ECASSYError.Create('Invalid pulse measurement at input '+Char(65+AB)+IntToStr(i));
End;

Procedure TCASSYSerial.GetECGInputs(i,AB : Integer; Var U1,U2,U3 : Double);
Begin
  AddCharParam(19);
  If SendCommand(i,20+(AB And 1),6) Then
  Begin
    U1:=ADVA(GetIntParam(1),mrBox);
    U2:=ADVA(GetIntParam(3),mrBox);
    U3:=ADVA(GetIntParam(5),mrBox);
  End
  Else
    Raise ECASSYError.Create('Invalid input '+Char(65+AB)+IntToStr(i));
End;

Function TCASSYSerial.GetClimateHumidity(i,AB : Integer) : Double;
Begin
  AddCharParam(27);
  If SendCommand(i,20+(AB And 1),4) Then
  Begin
    Result:=GetIntParam(1);
    If Result = -10000 Then
      Raise ECASSYError.Create('Invalid input '+Char(65+AB)+IntToStr(i));
    Result:=Result/100;
  End
  Else
    Raise ECASSYError.Create('Invalid input '+Char(65+AB)+IntToStr(i));
End;

Function TCASSYSerial.GetClimateTemperature(i,AB : Integer) : Double;
Begin
  AddCharParam(27);
  If SendCommand(i,20+(AB And 1),4) Then
  Begin
    Result:=GetIntParam(3);
    If Result = -10000 Then
      Raise ECASSYError.Create('Invalid input '+Char(65+AB)+IntToStr(i));
    Result:=Result/100;
  End
  Else
    Raise ECASSYError.Create('Invalid input '+Char(65+AB)+IntToStr(i));
End;


Function TCASSYSerial.GetMinInput(i,ABXY,Range : Integer) : Double;
Begin
  AddCharParam(Range);
  If SendCommand(i,22+(ABXY And 1)+40*(ABXY And 2),10) Then
    Result:=ADVA(GetIntParam(1),Range)
  Else
    Raise ECASSYError.Create('Input '+Char(65+ABXY)+IntToStr(i)+' not ready');
End;

Function TCASSYSerial.GetMaxInput(i,ABXY,Range : Integer) : Double;
Begin
  AddCharParam(Range);
  If SendCommand(i,22+(ABXY And 1)+40*(ABXY And 2),10) Then
    Result:=ADVA(GetIntParam(3),Range)
  Else
    Raise ECASSYError.Create('Input '+Char(65+ABXY)+IntToStr(i)+' not ready');
End;

Function TCASSYSerial.GetMeanInput(i,ABXY,Range : Integer) : Double;
Begin
  AddCharParam(Range);
  If SendCommand(i,22+(ABXY And 1)+40*(ABXY And 2),10) Then
    Result:=ADVA(GetIntParam(5),Range)
  Else
    Raise ECASSYError.Create('Input '+Char(65+ABXY)+IntToStr(i)+' not ready');
End;

Function TCASSYSerial.GetRMSInput(i,ABXY,Range : Integer) : Double;
Begin
  AddCharParam(Range);
  If SendCommand(i,22+(ABXY And 1)+40*(ABXY And 2),10) Then
    Result:=Abs(ADVA(Round(Sqrt(GetLongParam(7))),Range))
  Else
    Raise ECASSYError.Create('Input '+Char(65+ABXY)+IntToStr(i)+' not ready');
End;

Function TCASSYSerial.GetCosPhiInput(i,ABXY,RangeA,RangeB : Integer) : Double;
Var SumA,
    SumB  : LongInt;
Begin
  AddCharParam(RangeA);
  AddCharParam(RangeB);
  If SendCommand(i,24+40*(ABXY And 2),12) Then
  Begin
    SumA:=GetLongParam(1);
    SumB:=GetLongParam(5);
    If (SumA <> 0) And (SumB <> 0) Then
    Begin
      Result:=GetLongParam(9)/Sqrt(Abs(SumA))/Sqrt(Abs(SumB));
      If Result > 1 Then
        Result:=1;
      If Result < -1 Then
        Result:=-1;
    End
    Else
      Raise ECASSYError.Create('Phase not defined');
  End
  Else
    Raise ECASSYError.Create('Inputs A'+IntToStr(i)+' and B'+IntToStr(i)+' not ready');
End;

Function TCASSYSerial.GetPhiInput(i,ABXY,RangeA,RangeB : Integer) : Double;
Var SumA,
    SumB  : LongInt;
Begin
  AddCharParam(RangeA);
  AddCharParam(RangeB);
  If SendCommand(i,24+40*(ABXY And 2),12) Then
  Begin
    SumA:=GetLongParam(1);
    SumB:=GetLongParam(5);
    If (SumA <> 0) And (SumB <> 0) Then
    Begin
      Result:=GetLongParam(9)/Sqrt(Abs(SumA))/Sqrt(Abs(SumB));
      If Result > 1 Then
        Result:=1;
      If Result < -1 Then
        Result:=-1;
      Result:=ArcCos(Result)/Pi*180;
      If (SumA < 0) Or (SumB < 0) Then
        Result:=-Result;
    End
    Else
      Raise ECASSYError.Create('Phase not defined');
  End
  Else
    Raise ECASSYError.Create('Inputs A'+IntToStr(i)+' and B'+IntToStr(i)+' not ready');
End;

Procedure TCASSYSerial.SetMeanTime(Value : Double);
Begin
  If Value >= 0.001 Then
  Begin
    FMeanTime:=Value;
    AddIntParam(Round(1000*FMeanTime));
    SendCommand(0,47,0);
  End;
End;

Procedure TCASSYSerial.SendSerialSensorData(i,AB,Bits,Data : Integer);
Begin
  AddCharParam(Bits);
  AddIntParam(Data);
  If Not SendCommand(i,45+(AB And 1),0) Then
    Raise ECASSYError.Create('Input '+Char(65+AB)+IntToStr(i)+' not ready');
End;


(****************************************************************************
*                            Relais - Routinen                              *
****************************************************************************)

Function TCASSYSerial.GetRelay(i : Integer) : Boolean;
Begin
  Result:=FRelays[i];
End;

Procedure TCASSYSerial.SetRelay(i : Integer; b : Boolean);
Begin
  FRelays[i]:=b;
  AddCharParam(Ord(Relays[i]));
  If Not SendCommand(i,43,0) Then
    Raise ECASSYError.Create('Invalid relay R'+IntToStr(i));
End;

Function TCASSYSerial.GetSource(i : Integer) : Double;
Begin
  Result:=FSources[i];
End;

Procedure TCASSYSerial.SetSource(i : Integer; r : Double);
Begin
  If r < 0.05 Then
    r:=0;
  If r > 0.95 Then
    r:=1;
  FSources[i]:=r;
  AddCharParam(Round(100*Sources[i]));
  If Not SendCommand(i,44,0) Then
    Raise ECASSYError.Create('Invalid source S'+IntToStr(i));
End;


(****************************************************************************
*                          Oszilloskop - Routinen                           *
****************************************************************************)


Procedure TCASSYSerial.ResetOscilloscope(i : Integer; dt : Double; n, Trigger, TriggerValue : Integer);
Begin
  AddIntParam(Round(dt*100000));
  AddIntParam(n);
  AddCharParam(Trigger);
  AddIntParam(TriggerValue);
  If Not SendCommand(i,26,0) Then
    Raise ECASSYError.Create('Oscilloscope error in CASSY '+IntToStr(i));
End;


Procedure TCASSYSerial.StartOscilloscope(i : Integer);
Begin
  If Not SendCommand(i,27,0) Then
    Raise ECASSYError.Create('Oscilloscope error in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.StopOscilloscope(i : Integer);
Begin
  If Not SendCommand(i,28,0) Then
    Raise ECASSYError.Create('Oscilloscope error in CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetOscilloscopeCounter(i : Integer) : Integer;
Begin
  If SendCommand(i,29,3) Then
  Begin
    FOscilloscopeStatus:=TOscilloscopeStatus(GetByteParam(1));
    Result:=GetIntParam(2);
  End
  Else
    Raise ECASSYError.Create('Oscilloscope error in CASSY '+IntToStr(i));
End;

Function TCASSYSerial.FillOscilloscopeArray(i,ABXY : Integer; Start,Count,Delta : Integer) : Integer;
Var NewRead,
    NumberOfBytesRead,
    j,k,kk    : DWORD;
    LastData,
    Diff      : Integer;
    TimeOut,
    Ende      : Boolean;
    StartTime : DWORD;
Begin
  AddIntParam(Start);
  AddIntParam(Count);
  AddIntParam(Delta);
  If SendCommand(i,30+(ABXY And 1)+40*(ABXY And 2),1) Then
  Begin
    FOscilloscopeStatus:=TOscilloscopeStatus(GetByteParam(1));
    j:=0;
    k:=0;
    LastData:=0;
    NumberOfBytesRead:=0;
    StartTime:=TimeGetTime;
    TimeOut:=False;
    Ende:=False;
    Repeat
      NewRead:=Read(InputBuffer[NumberOfBytesRead],INPUTBUFFERSIZE-NumberOfBytesRead);
      If NewRead > 0 Then
      Begin
        Inc(NumberOfBytesRead,NewRead);
        Repeat
          kk:=k;
          If GetByteParam(j) And $E0 = 0 Then          // j, j+1 liefern 13-Bit Wert (inkl. Offset)
          Begin
            If j+1 < NumberOfBytesRead Then
            Begin
              LastData:=GetIntParam(j);
              If LastData And 4096 = 4096 Then
                LastData:=LastData Or -8192;           // jetzt ist LastData negativ
              OscilloscopeArray[k]:=LastData;
              Inc(j,2);
              Inc(k);
            End;
          End
          Else
            If GetByteParam(j) And $80 = $80 Then      // j liefert 7-Bit Differenz
            Begin
              Diff:=GetByteParam(j) And $7F;
              If Diff And 64 = 64 Then
                Diff:=Diff Or -128;                    // jetzt ist Diff negativ
              LastData:=LastData+Diff;
              OscilloscopeArray[k]:=LastData;
              Inc(j);
              Inc(k);
            End
            Else
              If GetByteParam(j) And $C0 = $40 Then    // j liefert 2 3-Bit Differenzen
              Begin
                Diff:=(GetByteParam(j) And $3F) ShR 3;
                If Diff And 4 = 4 Then
                  Diff:=Diff Or -8;                    // jetzt ist Diff negativ
                LastData:=LastData+Diff;
                OscilloscopeArray[k]:=LastData;
                Diff:=GetByteParam(j) And $07;
                If Diff And 4 = 4 Then
                  Diff:=Diff Or -8;                    // jetzt ist Diff negativ
                LastData:=LastData+Diff;
                OscilloscopeArray[k+1]:=LastData;
                Inc(j);
                Inc(k,2);
              End
              Else
                Ende:=GetByteParam(j)=$20;
        Until (j = NumberOfBytesRead) Or (k = kk);     // solange, bis nichts weiter geht
        StartTime:=TimeGetTime;
        TimeOut:=False;
      End
      Else
        If TimeGetTime-StartTime > 50 Then               // max. 50 ms auf Antwort warten
          If TimeOut Then
            Raise ECASSYError.Create('Transmission error in CASSY '+IntToStr(i))
          Else
            TimeOut:=True;
    Until Ende;
    Result:=k;
  End
  Else
    Raise ECASSYError.Create('Oscilloscope error in CASSY '+IntToStr(i));
End;


(****************************************************************************
*                            Timer - Routinen                               *
****************************************************************************)

Function TCASSYSerial.GetTimerInput(i,AB,EF : Integer) : Boolean;
Begin
  If SendCommand(i,32+(AB And 1),1) Then
    Result:=(GetByteParam(1) And (1 ShL EF)) <> 0
  Else
    Raise ECASSYError.Create('Invalid timer input '+Char(69+EF)+Char(65+AB)+IntToStr(i));
End;


Procedure TCASSYSerial.ResetTimer(i,AB : Integer; TimerMode : TTimerMode; Run : Boolean;
                                  GateTime : Double; n : Integer; EEdge,FEdge : TTimerEdge);
Begin
  AddCharParam(Ord(TimerMode)+128*Ord(Run));
  Case TimerMode Of
    tmCounter,
    tmMCA:        AddLongParam(Round(GateTime*100));
    tmRecorder,
    tmRecorderE,
    tmRecorderF:  Begin
                    AddIntParam(n);
                    AddCharParam(Ord(EEdge));
                    AddCharParam(Ord(FEdge));
                  End;
    tmRecorderUS: Begin
                    AddIntParam(n);
                    AddCharParam(Round(GateTime*100));
                    AddCharParam(Ord(EEdge));
                  End;
    Else          Begin
                    AddIntParam(0);
                    AddIntParam(0);
                  End;
  End;
  If Not SendCommand(i,34+(AB And 1),0) Then
    Raise ECASSYError.Create('Timer error in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.ResetMCACoTimer(i,AB : Integer; E1,E2, dt1,dt2 : Integer);
Begin
  AddCharParam(Ord(tmMCACo));
  AddCharParam(E1 Div 8);
  AddCharParam(E2 Div 8);
  AddCharParam(dt1);
  AddCharParam(dt2);
  If Not SendCommand(i,34+(AB And 1),0) Then
    Raise ECASSYError.Create('Timer error in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.SyncTimer(i : Integer; SyncRelay,SyncSource : Boolean);
Begin
  AddCharParam(Ord(SyncRelay)+2*Ord(SyncSource));
  If Not SendCommand(i,36,0) Then
    Raise ECASSYError.Create('Timer error in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.StartTimer(i : Integer);
Begin
  If Not SendCommand(i,37,0) Then
    Raise ECASSYError.Create('Timer error in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.StopTimer(i : Integer);
Begin
  If Not SendCommand(i,38,0) Then
    Raise ECASSYError.Create('Timer error in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.GetTimerCounter(i,AB : Integer; Var RemainingTime : Double;
                                                       Var n : Cardinal);
Begin
  If SendCommand(i,39+(AB And 1),10) Then
  Begin
    If (TTimerMode(GetByteParam(1)) = tmCounter) Or (TTimerMode(GetByteParam(1)) = tmMCA) Then
      FTimerStatus:=TTimerStatus(GetByteParam(2))
    Else
      FTimerStatus:=tsInvalid;
    RemainingTime:=GetCardinalParam(3)/100.0;
    n:=GetCardinalParam(7);
  End
  Else
    Raise ECASSYError.Create('Timer error in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.GetTimerRecorder(i,AB : Integer; Var Time : Double;
                                                        Var nE,nF : Integer);
Begin
  If SendCommand(i,39+(AB And 1),10) Then
  Begin
    If TTimerMode(GetByteParam(1)) In [tmRecorder,tmRecorderE,tmRecorderF,tmRecorderUS] Then
      FTimerStatus:=TTimerStatus(GetByteParam(2))
    Else
      FTimerStatus:=tsInvalid;
    Time:=GetCardinalParam(3)*0.00000025;
    nE:=GetIntParam(7);
    nF:=GetIntParam(9);
  End
  Else
    Raise ECASSYError.Create('Timer error in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.GetTimerBMW(i,AB : Integer; Var Time,Position : Double);
Begin
  If SendCommand(i,39+(AB And 1),10) Then
  Begin
    If TTimerMode(GetByteParam(1)) = tmBMW Then
      FTimerStatus:=TTimerStatus(GetByteParam(2))
    Else
      FTimerStatus:=tsInvalid;
    Time:=GetCardinalParam(3)*0.00000025;
    Position:=GetCardinalParam(7)/1000.0;
  End
  Else
    Raise ECASSYError.Create('Timer error in CASSY '+IntToStr(i));
End;



Function TCASSYSerial.GetTimerBMWTime(i,AB : Integer) : Double;
Var Dummy : Double;
Begin
  GetTimerBMW(i,AB,Result,Dummy);
End;

Function TCASSYSerial.GetTimerBMWPosition(i,AB : Integer) : Double;
Var Dummy : Double;
Begin
  GetTimerBMW(i,AB,Dummy,Result);
End;


Function TCASSYSerial.GetTimerCounterRemainingTime(i, AB : Integer) : Double;
Var Dummy : Cardinal;
Begin
  GetTimerCounter(i,AB,Result,Dummy);
End;

Function TCASSYSerial.GetTimerCounterCounter(i,AB : Integer) : Cardinal;
Var Dummy : Double;
Begin
  GetTimerCounter(i,AB,Dummy,Result);
End;


Function TCASSYSerial.GetTimerRecorderTime(i,AB : Integer) : Double;
Var Dummy : Integer;
Begin
  GetTimerRecorder(i,AB,Result,Dummy,Dummy);
End;

Function TCASSYSerial.GetTimerRecorderCounter(i,AB,EF : Integer) : Integer;
Var Dummy1 : Double;
    Dummy2 : Integer;
Begin
  If EF = 0 Then
    GetTimerRecorder(i,AB,Dummy1,Result,Dummy2)
  Else
    GetTimerRecorder(i,AB,Dummy1,Dummy2,Result);
End;


Function TCASSYSerial.FillTimerArray(i,AB,EF : Integer; Start,Count : Integer) : Integer;
Var NewRead,
    NumberOfBytesRead,
    j,k,kk    : DWORD;
    Overflows : Integer;
    TimeOut,
    Ende      : Boolean;
    StartTime : DWORD;
Begin
  AddCharParam(EF);
  AddIntParam(Start);
  AddIntParam(Count);
  If SendCommand(i,41+(AB And 1),1) Then
  Begin
    FTimerStatus:=TTimerStatus(GetByteParam(1));
    j:=0;
    k:=0;
    Overflows:=0;
    NumberOfBytesRead:=0;
    StartTime:=TimeGetTime;
    TimeOut:=False;
    Ende:=False;
    Repeat
      NewRead:=Read(InputBuffer[NumberOfBytesRead],INPUTBUFFERSIZE-NumberOfBytesRead);
      If NewRead > 0 Then
      Begin
        Inc(NumberOfBytesRead,NewRead);
        Repeat
          kk:=k;
          If j+4 < NumberOfBytesRead Then
          Begin
            With TimerArray[k] Do
            Begin
              Edge:=TTimerEdge(GetByteParam(j)+1);
              Time:=1073.741824*Overflows+GetCardinalParam(j+1)*0.00000025;
              If (k > 0) And (Time < TimerArray[k-1].Time) Then
              Begin
                Inc(Overflows);
                Time:=Time+1073.741824;                  // passiert etwa alle 17 Minuten einmal
              End;
            End;
            Inc(j,5);
            Inc(k);
          End
          Else
            If j < NumberOfBytesRead Then
              Ende:=GetByteParam(j)=$FF;
        Until (j = NumberOfBytesRead) Or (k = kk);       // solange, bis nichts weiter geht
        StartTime:=TimeGetTime;
        TimeOut:=False;
      End
      Else
        If TimeGetTime-StartTime > 50 Then               // max. 50 ms auf Antwort warten
          If TimeOut Then
            Raise ECASSYError.Create('Transmission error in CASSY '+IntToStr(i))
          Else
            TimeOut:=True;
    Until Ende;
    Result:=k;
  End
  Else
    Raise ECASSYError.Create('Timer error in CASSY '+IntToStr(i));
End;


Function TCASSYSerial.FillMCAArray(i,AB : Integer; Start,Count,Delta,Sum : Integer) : Integer;
Var NewRead,
    NumberOfBytesRead,
    j,k,kk    : DWORD;
    TimeOut,
    Ende      : Boolean;
    StartTime : DWORD;
Begin
  AddIntParam(Start);
  AddIntParam(Count);
  AddIntParam(Delta);
  AddCharParam(Sum);
  If SendCommand(i,60+(AB And 1),1) Then
  Begin
    FTimerStatus:=TTimerStatus(GetByteParam(1));
    j:=0;
    k:=0;
    NumberOfBytesRead:=0;
    StartTime:=TimeGetTime;
    TimeOut:=False;
    Ende:=False;
    Repeat
      NewRead:=Read(InputBuffer[NumberOfBytesRead],INPUTBUFFERSIZE-NumberOfBytesRead);
      If NewRead > 0 Then
      Begin
        Inc(NumberOfBytesRead,NewRead);
        Repeat
          kk:=k;
          If GetByteParam(j) And $E0 = 0 Then         // j, j+1 liefern 13-Bit Differenz
          Begin
            If j+1 < NumberOfBytesRead Then
            Begin
              MCAArray[k]:=GetIntParam(j);
              Inc(j,2);
              Inc(k);
            End;
          End
          Else
            If GetByteParam(j) And $80 = $80 Then     // j liefert 7-Bit Differenz
            Begin
              MCAArray[k]:=GetByteParam(j) And $7F;
              Inc(j);
              Inc(k);
            End
            Else
              If GetByteParam(j) And $C0 = $40 Then   // j liefert 2 3-Bit Differenzen
              Begin
                MCAArray[k]:=(GetByteParam(j) And $3F) ShR 3;
                MCAArray[k+1]:=GetByteParam(j) And $07;
                Inc(j);
                Inc(k,2);
              End
              Else
                Ende:=GetByteParam(j)=$20;
        Until (j = NumberOfBytesRead) Or (k = kk);       // solange, bis nichts weiter geht
        StartTime:=TimeGetTime;
        TimeOut:=False;
      End
      Else
       If TimeGetTime-StartTime > 50 Then                // max. 50 ms auf Antwort warten
         If TimeOut Then
           Raise ECASSYError.Create('Transmission error in CASSY '+IntToStr(i))
         Else
           TimeOut:=True;
    Until Ende;
    Result:=k;
  End
  Else
    Raise ECASSYError.Create('MCA error in CASSY '+IntToStr(i));
End;

(****************************************************************************
*                     spezielle Power-CASSY - Routinen                      *
****************************************************************************)


Function TCASSYSerial.GetMinLimit(i,XY,Range : Integer) : Double;
Begin
  Result:=ADVA(FMinLimits[i,XY],Range);
End;

Function TCASSYSerial.GetMaxLimit(i,XY,Range : Integer) : Double;
Begin
  Result:=ADVA(FMaxLimits[i,XY],Range);
End;

Procedure TCASSYSerial.SetMinLimit(i,XY,Range : Integer; Value : Double);
Begin
  SetMinMaxLimits(i,XY,VADA(Value,Range),FMaxLimits[i,XY]);
End;

Procedure TCASSYSerial.SetMaxLimit(i,XY,Range : Integer; Value : Double);
Begin
  SetMinMaxLimits(i,XY,FMinLimits[i,XY],VADA(Value,Range));
End;

Procedure TCASSYSerial.SetMinMaxLimits(i,XY,Min,Max : Integer);
Begin
  If (Min <> FMinLimits[i,XY]) Or (Max <> FMaxLimits[i,XY]) Then
  Begin
    FMinLimits[i,XY]:=Min;
    FMaxLimits[i,XY]:=Max;
    AddIntParam(Min);
    AddIntParam(Max);
    If Not SendCommand(i,49+16*(XY And 1),0) Then
      Raise ECASSYError.Create('Invalid output '+Char(88+XY)+IntToStr(i));
  End;
End;

Procedure TCASSYSerial.InitFunctionGenerator(i : Integer; WaveForm : TWaveForm; f : Double; a,offset,ratio : Integer);
Begin
  AddCharParam(Ord(WaveForm));
  AddLongParam(Round(1000*f));
  AddIntParam(a);
  AddIntParam(offset);
  AddCharParam(ratio);
  If Not SendCommand(i,50,0) Then
    Raise ECASSYError.Create('Function generator error in CASSY '+IntToStr(i));
End;

Function TCASSYSerial.SendWaveFormArray(i : Integer; Count : Integer) : Integer;
Var LastData,
    Diff,
    j     : Integer;
    StockedDiff : Byte;
Begin
  StopFunctionGenerator(i);  // vorher stoppen, damit Power-CASSY genug Rechenzeit zum Dekomprimieren hat
  LastData:=0;
  StockedDiff:=0;
  For j:=0 To Count-1 Do
  Begin
    Diff:=WaveFormArray[j]-LastData;
    LastData:=WaveFormArray[j];
    If ((Diff And -64) <> 0) And ((Diff And -64) <> -64) Then    // Abweichung zu LastData > 7 Bit
    Begin
      If StockedDiff <> 0 Then
        AddCharParam(StockedDiff);
      StockedDiff:=0;
      AddIntParam(LastData And $1FFF);                           // nur 13 Bit
      Continue;
    End;
    If ((Diff And -4) <> 0) And ((Diff And -4) <> -4) Then       // Abweichung zu LastData > 3 Bit
    Begin
      If StockedDiff <> 0 Then
        AddCharParam(StockedDiff);
      StockedDiff:=0;
      AddCharParam(Diff And $FF Or $80);
      Continue;
    End;
    If StockedDiff <> 0 Then                                     // 2mal hintereinander in 3 Bit
    Begin
      AddCharParam(((StockedDiff And $07) ShL 3) Or (Diff And $07) Or $40);
      StockedDiff:=0;
      Continue;
    End;
    StockedDiff:=Diff And $FF Or $80;
  End;
  If StockedDiff <> 0 Then
    AddCharParam(StockedDiff);
  AddCharParam($20);                                             // Endekennung
  If SendCommand(i,51,2) Then
    Result:=GetIntParam(1)
  Else
    Raise ECASSYError.Create('Function generator error in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.StartFunctionGenerator(i : Integer);
Begin
  If Not SendCommand(i,52,0) Then
    Raise ECASSYError.Create('Function generator error in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.StopFunctionGenerator(i : Integer);
Begin
  If Not SendCommand(i,53,0) Then
    Raise ECASSYError.Create('Function generator error in CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetFunctionGeneratorCounter(i : Integer) : Integer;
Begin
  If SendCommand(i,54,3) Then
  Begin
    FFunctionGeneratorStatus:=TFunctionGeneratorStatus(GetByteParam(1));
    Result:=GetIntParam(2);
  End
  Else
    Raise ECASSYError.Create('Function generator error in CASSY '+IntToStr(i));
End;


(****************************************************************************
*                      spezielle Profi-CASSY - Routinen                     *
****************************************************************************)

Function TCASSYSerial.GetSlaveAddress(i : Integer) : Integer;
Begin
  If SendCommand(i,10,1) Then
    Result:=GetByteParam(1)
  Else
    Raise ECASSYError.Create('Invalid PROFIBUS slave at CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.SetSlaveAddress(i,Addr : Integer);
Begin
  AddCharParam(Addr);
  If SendCommand(i,11,0) Then
    FDigOutputs[i]:=0                // slave is just resetted
  Else
    Raise ECASSYError.Create('Invalid PROFIBUS slave at CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetSlaveActive(i : Integer) : Boolean;
Begin
  If SendCommand(i,12,1) Then
    Result:=GetByteParam(1) <> 0
  Else
    Raise ECASSYError.Create('Invalid PROFIBUS slave at CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetBitInput(i,Bit : Integer) : Boolean;
Begin
  AddCharParam(Bit);
  If SendCommand(i,80,1) Then
    Result:=GetByteParam(1) <> 0
  Else
    Raise ECASSYError.Create('Invalid digital input at CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetBitOutput(i,Bit : Integer) : Boolean;
Begin
  Result:=(FDigOutputs[i] And (1 ShL Bit)) <> 0;
End;

Procedure TCASSYSerial.SetBitOutput(i,Bit : Integer; Value : Boolean);
Begin
  If Value Then
    FDigOutputs[i]:=FDigOutputs[i] Or (1 ShL Bit)
  Else
    FDigOutputs[i]:=FDigOutputs[i] And Not (1 ShL Bit);
  AddCharParam(Bit);
  AddCharParam(Ord(Value));
  If Not SendCommand(i,81,0) Then
    Raise ECASSYError.Create('Invalid digital output at CASSY '+IntToStr(i));
End;


Function TCASSYSerial.GetDigInput(i : Integer) : Integer;
Begin
  If SendCommand(i,82,2) Then
    Result:=GetWordParam(1)
  Else
    Raise ECASSYError.Create('Invalid digital input at CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetDigOutput(i : Integer) : Integer;
Begin
  Result:=FDigOutputs[i];
End;

Procedure TCASSYSerial.SetDigOutput(i,Value : Integer);
Begin
  FDigOutputs[i]:=Value;
  AddIntParam(Value);
  If Not SendCommand(i,83,0) Then
    Raise ECASSYError.Create('Invalid digital output at CASSY '+IntToStr(i));
End;


(****************************************************************************
*                      spezielle Fun-CASSY - Routinen                       *
****************************************************************************)

Function TCASSYSerial.GetCounterMode(i,Bit : Integer) : TCounterMode;
Begin
  Result:=FCounterModes[i,Bit];
End;

Procedure TCASSYSerial.SetCounterMode(i,Bit : Integer; Mode : TCounterMode);
Begin
  FCounterModes[i,Bit]:=Mode;
  AddCharParam(Bit);
  AddCharParam(Ord(Mode));
  If Not SendCommand(i,84,0) Then
    Raise ECASSYError.Create('Invalid counter in CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetCounterDelay(i : Integer) : Integer;
Begin
  Result:=FCounterDelays[i];
End;

Procedure TCASSYSerial.SetCounterDelay(i,Delay : Integer);
Begin
  FCounterDelays[i]:=Delay;
  AddIntParam(Delay);
  If Not SendCommand(i,85,0) Then
    Raise ECASSYError.Create('Invalid counter in CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetCounter(i,Bit : Integer) : Integer;
Begin
  AddCharParam(Bit);
  If SendCommand(i,86,2) Then
    Result:=GetIntParam(1)
  Else
    Raise ECASSYError.Create('Invalid counter in CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.SetCounter(i,Bit,Value : Integer);
Begin
  AddCharParam(Bit);
  AddIntParam(Value);
  If Not SendCommand(i,87,0) Then
    Raise ECASSYError.Create('Invalid counter in CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetReferencePoint(i : Integer) : TReferencePoint;
Begin
  Result:=FReferencePoints[i];
End;

Procedure TCASSYSerial.SetReferencePoint(i : Integer; ReferencePoint : TReferencePoint);
Begin
  FReferencePoints[i]:=ReferencePoint;
  AddCharParam(Ord(ReferencePoint));
  If Not SendCommand(i,88,0) Then
    Raise ECASSYError.Create('Invalid reference point CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetStepperDelay(i : Integer) : Integer;
Begin
  Result:=FStepperDelays[i];
End;

Procedure TCASSYSerial.SetStepperDelay(i,Delay : Integer);
Begin
  FStepperDelays[i]:=Delay;
  AddIntParam(Delay);
  If Not SendCommand(i,89,0) Then
    Raise ECASSYError.Create('Invalid reference point CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetPhysPosition(i : Integer) : TPoint;
Begin
  If SendCommand(i,90,4) Then
    Result:=Point(GetIntParam(1),GetIntParam(3))
  Else
    Raise ECASSYError.Create('Invalid position CASSY '+IntToStr(i));
End;

Function TCASSYSerial.GetPosition(i : Integer) : TPoint;
Begin
  If SendCommand(i,91,4) Then
    Result:=Point(GetIntParam(1),GetIntParam(3))
  Else
    Raise ECASSYError.Create('Invalid position CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.SetPosition(i : Integer; Pos : TPoint);
Begin
  AddIntParam(Pos.x);
  AddIntParam(Pos.y);
  If Not SendCommand(i,92,0) Then
    Raise ECASSYError.Create('Invalid position CASSY '+IntToStr(i));
End;

Procedure TCASSYSerial.MoveToRelativePosition(i : Integer; RelPos : TPoint);
Begin
  AddIntParam(RelPos.x);
  AddIntParam(RelPos.y);
  If Not SendCommand(i,93,0) Then
    Raise ECASSYError.Create('Invalid position CASSY '+IntToStr(i));
End;



(****************************************************************************
*                     spezielle CASSY-Display - Routinen                    *
****************************************************************************)


Function TLoggerArray.GetTimesValid(i : Integer) : Boolean;
Begin
  Result:=(i < Count) And (FTimes[i] >= 0);
End;

Function TLoggerArray.GetValuesValid(i : Integer) : Boolean;
Begin
  Result:=FValuesValid[i];
End;

Function TLoggerArray.GetTime(i : Integer) : Double;
Begin
  If TimesValid[i] Then
    Result:=FTimes[i]
  Else
    Raise ECASSYError.Create('Time not valid');
End;

Function TLoggerArray.GetValue(i : Integer) : Double;
Begin
  If ValuesValid[i] Then
    Result:=FValues[i]
  Else
    Raise ECASSYError.Create('Value not valid');
End;


Function TCASSYSerial.GetDisplayTime : TDateTime;
Begin
  If SendCommand(1,10,7) Then
    Result:=EncodeTime(GetByteParam(1),GetByteParam(2),GetByteParam(3),0)+
            EncodeDate(GetIntParam(6),GetByteParam(5),GetByteParam(4))
  Else
    Raise ECASSYError.Create('Error reading time of CASSY-Display');
End;

Procedure TCASSYSerial.SetDisplayTime(Value : TDateTime);
Var Year,Month,Day,
    Hour,Min,Sec,mSec : Word;
Begin
  DecodeDate(Value,Year,Month,Day);
  DecodeTime(Value,Hour,Min,Sec,mSec);
  AddCharParam(Hour);
  AddCharParam(Min);
  AddCharParam(Sec);
  AddCharParam(Day);
  AddCharParam(Month);
  AddIntParam(Year);
  If Not SendCommand(1,11,0) Then
    Raise ECASSYError.Create('Error setting time of CASSY-Display');
End;


Function TCASSYSerial.FillLoggerArray(i : Integer) : Integer;
Const CD_OVERFLOW       = 32010;
      CD_INVALID        = 32050;
      CD_TIMEOUT        = 32100;
      CD_NEWMEASUREMENT = 32070;
      CD_NEWRANGES      = 32072;
      CD_NEWINTERVAL    = 32073;

Var NewRead,
    NumberOfBytesRead,
    j,k,kk,
    StartTime : DWORD;
    TimeOut,
    Waiting   : Boolean;
    nextDec,
    Value     : Integer;
    nextMin,
    nextMax,
    Faktor    : Double;
    MeasInterval : Double;     // in Tagen
    MeasTime     : TDateTime;

Function EncodeTimeDate(j : Integer) : TDateTime;
Begin
  Try
    Result:=EncodeTime(GetByteParam(j),GetByteParam(j+1),GetByteParam(j+2),0)+
            EncodeDate(GetIntParam(j+5),GetByteParam(j+4),GetByteParam(j+3));
  Except
    Result:=0;
  End;
End;

Begin
  AddCharParam(i);
  If SendCommand(1,12,2) Then
    With LoggerArray Do
    Begin
      FCount:=GetIntParam(1);
      j:=0;
      k:=0;
      Faktor:=1;
      nextDec:=0;
      nextMin:=0;
      nextMax:=0;
      MeasTime:=0;
      FStartDateTime:=0;
      FCASSY:=0;
      FAB:=0;
      FSymbol:='';
      FUnit:='';
      FDec:=0;
      FMin:=1000000;
      FMax:=-1000000;
      MeasInterval:=0;
      NumberOfBytesRead:=0;
      StartTime:=TimeGetTime;
      TimeOut:=False;
      Repeat
        MoveMemory(InputBuffer+0,InputBuffer+j,NumberOfBytesRead-j);
        System.Dec(NumberOfBytesRead,j);
        j:=0;
        NewRead:=Read(InputBuffer[NumberOfBytesRead],INPUTBUFFERSIZE-NumberOfBytesRead);
        If NewRead > 0 Then
        Begin
          Inc(NumberOfBytesRead,NewRead);
          Repeat
            Waiting:=True;
            If j+2 <= NumberOfBytesRead Then
            Begin
              Value:=GetIntParam(j);
              Case Value Of
                CD_NEWMEASUREMENT: If j+4 <= NumberOfBytesRead Then
                                   Begin
                                     Waiting:=False;
                                     FCASSY:=GetByteParam(j+2); // 1..8
                                     FAB:=GetByteParam(j+3);    // 0..1
                                     If k > 0 Then
                                     Begin
                                       FTimes[k]:=-1;                 // Invalid
                                       FValuesValid[k]:=False;
                                       Inc(k);
                                     End;
                                     Inc(j,4);
                                   End;
                CD_NEWRANGES:      If j+31 <= NumberOfBytesRead Then
                                   Begin
                                     Waiting:=False;
                                     FSymbol:=PChar(InputBuffer+j+5);
                                     FUnit:=PChar(InputBuffer+j+24);
                                     nextDec:=GetByteParam(j+18);
                                     Faktor:=1;
                                     For kk:=1 To nextDec Do
                                       Faktor:=Faktor/10;
                                     nextMin:=Faktor*GetIntParam(j+20);
                                     nextMax:=Faktor*GetIntParam(j+22);
                                     Inc(j,31);
                                   End;
                CD_NEWINTERVAL:    If j+13 <= NumberOfBytesRead Then
                                   Begin
                                     Waiting:=False;
                                     MeasTime:=EncodeTimeDate(j+2);
                                     MeasInterval:=GetCardinalParam(j+9)/10.0/86400;
                                     If (k = 0) Or Not TimesValid[k-1] Then
                                       FStartDateTime:=MeasTime;
                                     Inc(j,13);
                                   End;
                Else               Begin
                                     Waiting:=False;
                                     FTimes[k]:=(MeasTime-Trunc(StartDateTime))*86400;
                                     MeasTime:=MeasTime+MeasInterval;
                                     FValuesValid[k]:=(Value <> CD_INVALID) And (Value <> CD_TIMEOUT) And (Value <> CD_OVERFLOW);
                                     If FValuesValid[k] Then
                                     Begin
                                       FValues[k]:=Value*Faktor;
                                       If FDec < nextDec Then
                                         FDec:=nextDec;
                                       If FMin > nextMin Then
                                         FMin:=nextMin;
                                       If FMax < nextMax Then
                                         FMax:=nextMax;
                                     End;
                                     Inc(k);
                                     Inc(j,2);
                                   End;
              End;
            End;
          Until (k = Count) Or Waiting;                           // solange, bis fertig oder Daten fehlen
          StartTime:=TimeGetTime;
          TimeOut:=False;
        End
        Else
          If TimeGetTime-StartTime > 50 Then                      // max. 50 ms auf Antwort warten
            If TimeOut Then
              Raise ECASSYError.Create('Transmission error in Data Logger')
            Else
              TimeOut:=True;
      Until k = Count;
      Result:=Count;
    End
  Else
    Raise ECASSYError.Create('Data Logger column '+IntToStr(i)+' does not exist');
End;


Procedure Register;
Begin
  RegisterComponents('Leybold', [TCASSYSerial]);
End;

End.



