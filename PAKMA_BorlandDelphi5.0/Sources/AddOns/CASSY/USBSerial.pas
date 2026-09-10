unit USBSerial;

{$h+}

interface

uses
  Windows, Messages, SysUtils, Classes, Controls, Forms, Registry;

Const
  VID_LD            = $0F11;   // USB Vendor ID of Leybold Didactic GmbH
  PID_CASSY         = $1000;   // USB Product ID for all CASSY-S modules
  PID_POCKETCASSY   = $1010;   // USB Product ID for Pocket-CASSY
  PID_MOBILECASSY   = $1020;   // USB Product ID for Mobile-CASSY
  PID_COM3LAB       = $2000;   // USB Product ID for COM3LAB
  USBMaxReportSize  = 32;
  USBInReportCount  = 256;
  fBinary           = $0001;   // binary mode, no EOF check
  fDtrControlEnable = $0010;   // DTR flow control type
  fRtsControlEnable = $1000;   // RTS flow control enable

Type
  TParity = (pNone,pOdd,pEven,pMark,pSpace);
  TStopBits = (sb1_0,sb1_5,sb2_0);

  TUSBReport = Array [0..USBMaxReportSize] Of Char;

  TUSBReadThread = class(TThread)
  private
    hFile          : THandle;
    osRead,
    osReadEnd      : TOverlapped;
    InReportSize,
    InReportLow,
    InReportHigh   : Integer;
    InReportBuffer : Array [0..USBInReportCount-1] Of TUSBReport;
  public
    Constructor Create(hHIDFile : THandle; USBInReportSize : Integer; Signal : TOverlapped);
    Destructor Destroy; Override;
    Procedure Execute; Override;
  end;

	TUSBWriteThread = class(TThread)
  private
    hFile          : THandle;
    osWrite,
    osWriteEnd     : TOverlapped;
    OutReportSize  : Integer;
    OutReportValid : Boolean;
    OutReport      : TUSBReport;
  public
    Constructor Create(hHIDFile : THandle; USBOutReportSize : Integer; Signal : TOverlapped);
    Destructor Destroy; Override;
    Procedure Execute; Override;
  end;

  TCustomUSBSerial = class (TComponent)
  private
    { Private declarations }
    hFile          : THandle;
    FAutoPort      : Boolean;
    FDevicePath,
    FCommPort      : String;
    FUSB           : Boolean;
    FUSBOutReportSize,
    FUSBInReportSize,
    FUSBVersion    : Integer;
    osRead,
    osWrite        : TOverlapped;
    USBReadThread  : TUSBReadThread;
    USBWriteThread : TUSBWriteThread;
    ReadFilePending,
    FFullDuplex,
    FUseThreads    : Boolean;
    FDLLName       : String;
    DLL            : THandle;
    DLLConnected   : Boolean;
    DLLConnectedPID: Integer;
    DLLConnect     : Function : Integer; stdcall;
    DLLDisconnect  : Procedure; stdcall;
    DLLWrite       : Function(Buffer : PChar; Length : Integer) : Integer; stdcall;
    DLLRead        : Function(Var Buffer; MaxLength : Integer) : Integer; stdcall;
    FBaudrate,
    FPID,
    InReportSize,
    InReportStart  : Integer;
    InReport       : TUSBReport;
    FOnDevNodesChanged : TNotifyEvent;
    ResetMenuFade  : Boolean;

    Function  EventHandler(Var Msg: TMessage) : Boolean;
    Function  GetOpen : Boolean;
    Function  GetReadEvent : THandle;
    Function  GetWriteEvent : THandle;
    Procedure SetAutoPort(Value : Boolean);
    Procedure SetCommPort(Value : String);
    Procedure SetUSB(Value : Boolean);
    Procedure SetUseThreads(Value : Boolean);
    Procedure SetDLLName(Value : String);
    Procedure SetBaudrate(Value : Integer);
    Procedure SetPID(Value : Integer);
    Function  GetConnectedPID : Integer;
  protected
    Procedure Start;
    Procedure Stop;
    Function AlreadyOpen : Boolean; Virtual;
  public
    { Public declarations }
    Constructor Create(AOwner : TComponent); Override;
    Destructor Destroy; Override;
    Procedure Write(Buffer : PChar; Length : Integer); Virtual;
    Function Read(Var Buffer; MaxLength : DWORD) : DWORD; Virtual;
    Function USBInReportsAvailable : Boolean;
    Function AutoTestDevice : Boolean; Virtual;
    Property Open : Boolean read GetOpen;
    Property Handle : THandle read hFile;           // only valid if Open = True
    Property ReadEvent : THandle read GetReadEvent;
    Property WritEvent : THandle read GetWriteEvent;
    Property AutoPort : Boolean read FAutoPort write SetAutoPort;
    Property CommPort : String read FCommPort write SetCommPort;
    Property DevicePath : String read FDevicePath;  // only valid if Open = True
    Property USB : Boolean read FUSB write SetUSB;
    Property USBInReportSize : Integer read FUSBInReportSize write FUSBInReportSize;
    Property USBOutReportSize : Integer read FUSBOutReportSize write FUSBOutReportSize;
    Property USBVersion : Integer read FUSBVersion;
    Property FullDuplex : Boolean read FFullDuplex write FFullDuplex;
    Property UseThreads : Boolean read FUseThreads write SetUseThreads default True;
    Property DLLName : String read FDLLName write SetDLLName;
    Property Baudrate : Integer read FBaudrate write SetBaudrate;
    Property PID : Integer read FPID write SetPID;
    Property ConnectedPID : Integer read GetConnectedPID;
    Property OnDevNodesChanged : TNotifyEvent read FOnDevNodesChanged write FOnDevNodesChanged;
  end;

  TUSBSerial = class (TCustomUSBSerial)
  published
    { Published declarations }
    Property AutoPort;
    Property CommPort;
    Property USB;
    Property FullDuplex;
    Property UseThreads;
    Property DLLName;
    Property Baudrate;
    Property PID;
    Property OnDevNodesChanged;
  end;

procedure Register;

implementation

// USB HID declarations
Const
  WM_DEVICECHANGE       = $0219;
  DBT_DEVNODES_CHANGED  = $0007;

  DIGCF_DEFAULT         = $00000001;
  DIGCF_PRESENT         = $00000002;
  DIGCF_ALLCLASSES      = $00000004;
  DIGCF_PROFILE         = $00000008;
  DIGCF_DEVICEINTERFACE = $00000010;

Type
  PGUID = ^TGUID;
  TGUID = Record
    D1 : Integer;
    D2 : Word;
    D3 : Word;
    D4 : Array [0..7] Of Byte;
  End;

  HDEVINFO = THandle;

  PHIDDAttributes = ^THIDDAttributes;
  THIDDAttributes = Packed Record
    Size          : ULONG;
    VendorID      : Word;
    ProductID     : Word;
    VersionNumber : Word;
  End;

  PSPDevInfoData = ^TSPDevInfoData;
  TSPDevInfoData = Packed Record
    cbSize    : DWORD;
    ClassGuid : TGUID;
    DevInst   : DWORD;
    Reserved  : DWORD;
  End;

  PSPDeviceInterfaceData = ^TSPDeviceInterfaceData;
  TSPDeviceInterfaceData = Packed Record
    cbSize             : DWORD;
    InterfaceClassGuid : TGUID;
    Flags              : DWORD;
    Reserved           : DWORD;
  End;

  PSPDeviceInterfaceDetailData = ^TSPDeviceInterfaceDetailData;
  TSPDeviceInterfaceDetailData = Packed Record
    cbSize     : DWORD;
    DevicePath : Array [0..0] Of Char;
  End;

  PHIDPCaps = ^THIDPCaps;
  THIDPCaps = Packed Record
    Usage                     : Word;
    UsagePage                 : Word;
    InputReportByteLength     : Word;
    OutputReportByteLength    : Word;
    FeatureReportByteLength   : Word;
    Reserved                  : Array [0..16] of Word;

    NumberLinkCollectionNodes : Word;

    NumberInputButtonCaps     : Word;
    NumberInputValueCaps      : Word;
    NumberInputDataIndices    : Word;

    NumberOutputButtonCaps    : Word;
    NumberOutputValueCaps     : Word;
    NumberOutputDataIndices   : Word;

    NumberFeatureButtonCaps   : Word;
    NumberFeatureValueCaps    : Word;
    NumberFeatureDataIndices  : Word;
  end;

  PHIDPValueCaps = ^THIDPValueCaps;
  THIDPValueCaps = Packed Record
    UsagePage        : Word;
    ReportID         : Byte;
    IsAlias          : ByteBool;

    BitField         : Word;
    LinkCollection   : Word;

    LinkUsage        : Word;
    LinkUsagePage    : Word;

    IsRange          : ByteBool;
    IsStringRange    : ByteBool;
    IsDesignatorRange: ByteBool;
    IsAbsolute       : ByteBool;

    HasNull          : ByteBool;
    Reserved         : BYTE;
    BitSize          : Word;

    ReportCount      : Word;
    Reserved2        : Array [0..4] Of Word;

    UnitsExp         : ULONG;
    Units            : ULONG;

    LogicalMin, LogicalMax       : Integer;
    PhysicalMin, PhysicalMax     : Integer;

    UsageMin, UsageMax           : Word;
    StringMin, StringMax         : Word;
    DesignatorMin, DesignatorMax : Word;
    DataIndexMin, DataIndexMax   : Word;
  end;

  PHIDPButtonCaps = ^THIDPButtonCaps;
  THIDPButtonCaps = Packed Record
    UsagePage        : Word;
    ReportID         : Byte;
    IsAlias          : ByteBool;

    BitField         : Word;
    LinkCollection   : Word;

    LinkUsage        : Word;
    LinkUsagePage    : Word;

    IsRange          : ByteBool;
    IsStringRange    : ByteBool;
    IsDesignatorRange: ByteBool;
    IsAbsolute       : ByteBool;

    Reserved         : Array [0..9] Of ULONG;

    UsageMin, UsageMax           : Word;
    StringMin, StringMax         : Word;
    DesignatorMin, DesignatorMax : Word;
    DataIndexMin, DataIndexMax   : Word;
  end;

Var
  HIDDLL,
  SetupAPIDLL             : THandle;

  HidD_GetHidGuid         : Procedure(var HidGuid: TGUID) stdcall;
  HidD_GetAttributes      : Function(HidDeviceObject: THandle; Var HidAttrs: THIDDAttributes): LongBool; stdcall;
  HidD_FlushQueue         : Function(HidDeviceObject: THandle): LongBool; stdcall;
  HidD_SetNumInputBuffers : Function(HidDeviceObject: THandle; NumBufs: Integer): LongBool; stdcall;
  HidD_GetPreparsedData   : Function(HidDeviceObject: THandle; Var PreparsedData: DWORD): LongBool; stdcall;
  HidD_FreePreparsedData  : Function(PreparsedData: DWORD): LongBool; stdcall;
  HidP_GetCaps            : Function(PreparsedData: DWORD; Var Capabilities: THIDPCaps): Integer; stdcall;
  HidP_GetValueCaps       : Function(ReportType: DWORD; ValueCaps: PHIDPValueCaps; Var ValueCapsLength: Word; PreparsedData: DWORD): Integer; stdcall;
  HidP_GetButtonCaps      : Function(ReportType: DWORD; ButtonCaps: PHIDPButtonCaps; Var ButtonCapsLength: Word; PreparsedData: DWORD): Integer; stdcall;

  SetupDiGetClassDevs             : Function(ClassGuid: PGUID; const Enumerator: PChar; hWndParent: HWND; Flags: DWORD): HDEVINFO; stdcall;
  SetupDiEnumDeviceInterfaces     : Function(DeviceInfoSet: HDEVINFO; DeviceInfoData: PSPDevInfoData; var InterfaceClassGuid: TGUID;
                                             MemberIndex: DWORD; var DeviceInterfaceData: TSPDeviceInterfaceData): LongBool; stdcall;
  SetupDiGetDeviceInterfaceDetail : Function(DeviceInfoSet: HDEVINFO; DeviceInterfaceData: PSPDeviceInterfaceData;
                                             DeviceInterfaceDetailData: PSPDeviceInterfaceDetailData;
                                             DeviceInterfaceDetailDataSize: DWORD; RequiredSize: PDWORD;
                                             Device: PSPDevInfoData): LongBool; stdcall;
  SetupDiDestroyDeviceInfoList    : Function(DeviceInfoSet: HDEVINFO): LongBool; stdcall;


Constructor TUSBReadThread.Create(hHIDFile : THandle; USBInReportSize : Integer; Signal : TOverlapped);
Begin
  Inherited Create(True);
  InReportSize:=USBInReportSize;
  InReportHigh:=0;           // der nächste InReport
  InReportLow:=0;            // der älteste InReport
  osRead.hEvent:=CreateEvent(Nil,False,False,Nil);
  osRead.Offset:=0;
  osRead.OffsetHigh:=0;
  osReadEnd:=Signal;
  hFile:=hHIDFile;
  Priority:=tpTimeCritical;  // highest Priority
  Resume;
End;

Destructor TUSBReadThread.Destroy;
Begin
  Terminate;
  SetEvent(osRead.hEvent);
  WaitFor;
  CloseHandle(osRead.hEvent);
  Inherited Destroy;
End;

Procedure TUSBReadThread.Execute;
Var NextInReportHigh  : Integer;
    NumberOfBytesRead : DWORD;
Begin
  While Not Terminated Do
  Begin
    NextInReportHigh:=(InReportHigh+1) Mod USBInReportCount;
    If NextInReportHigh <> InReportLow Then  // noch Platz im Ringbuffer
    Begin
      ReadFile(hFile,InReportBuffer[InReportHigh],InReportSize+1,NumberOfBytesRead,@osRead);
      If WaitForSingleObject(osRead.hEvent,INFINITE) = WAIT_OBJECT_0 Then
      Begin
        InReportHigh:=NextInReportHigh;
        SetEvent(osReadEnd.hEvent);
      End;
    End
    Else
      Sleep(10);
  End;
End;


Constructor TUSBWriteThread.Create(hHIDFile : THandle; USBOutReportSize : Integer; Signal : TOverlapped);
Begin
  Inherited Create(True);
  OutReportValid:=False;
  OutReportSize:=USBOutReportSize;
  osWrite.hEvent:=CreateEvent(Nil,False,False,Nil);
  osWrite.Offset:=0;
  osWrite.OffsetHigh:=0;
  osWriteEnd:=Signal;
  hFile:=hHIDFile;
  Resume;
End;

Destructor TUSBWriteThread.Destroy;
Begin
  Terminate;
  SetEvent(osWrite.hEvent);
  WaitFor;
  CloseHandle(osWrite.hEvent);
  Inherited Destroy;
End;

Procedure TUSBWriteThread.Execute;
Var NumberOfBytesWritten : DWORD;
Begin
  While Not Terminated Do
  Begin
    WaitForSingleObject(osWrite.hEvent,INFINITE);  // wait for exit or for data to send
    If OutReportValid Then
    Begin
      WriteFile(hFile,OutReport,OutReportSize+1,NumberOfBytesWritten,@osWrite);
      If WaitForSingleObject(osWrite.hEvent,500) <> WAIT_OBJECT_0 Then  // wait until bytes written
        Terminate;
      OutReportValid:=False;
      SetEvent(osWriteEnd.hEvent);
    End;
  End;
End;


Constructor TCustomUSBSerial.Create(AOwner : TComponent);
Var VersionInfo : TOSVERSIONINFO;
    MenuFade    : LongBool;
Begin
  Inherited Create(AOwner);
  FAutoPort:=False;
  FCommPort:='COMx';
  FUSB:=False;
  FUSBOutReportSize:=8;
  FUSBInReportSize:=8;
  FUSBVersion:=0;
  hFile:=INVALID_HANDLE_VALUE;
  osRead.hEvent:=CreateEvent(Nil,False,False,Nil);
  osRead.Offset:=0;
  osRead.OffsetHigh:=0;
  osWrite.hEvent:=CreateEvent(Nil,False,False,Nil);
  osWrite.Offset:=0;
  osWrite.OffsetHigh:=0;
  ReadFilePending:=False;
  FUseThreads:=True;
  FDLLName:='';
  DLL:=0;
  DLLConnected:=False;
  DLLConnectedPID:=0;
  FFullDuplex:=False;
  FBaudrate:=38400;
  FPID:=-1;
  FOnDevNodesChanged:=Nil;
  Application.HookMainWindow(EventHandler);

  // Windows 2000 has problems with the USB HID driver during fading menus,
  // so just switch it off during TCustomUSBSerial
  ResetMenuFade:=False;
  VersionInfo.dwOSVersionInfoSize:=SizeOf(VersionInfo);
  GetVersionEx(VersionInfo);
  If (VersionInfo.dwPlatformID = VER_PLATFORM_WIN32_NT) And
     (VersionInfo.dwMajorVersion = 5) And
     (VersionInfo.dwMinorVersion = 0) And                 // Windows 2000 only
     SystemParametersInfo($1012,0,@MenuFade,0) And        // SPI_GETMENUFADE
     MenuFade Then
  Begin
    SystemParametersInfo($1013,0,Pointer(False),0);       // SPI_SETMENUFADE
    ResetMenuFade:=True;
  End;
End;

Destructor TCustomUSBSerial.Destroy;
Begin
  If ResetMenuFade Then
    SystemParametersInfo($1013,0,Pointer(True),0);        // SPI_SETMENUFADE
  Application.UnhookMainWindow(EventHandler);
  Stop;
  CloseHandle(osRead.hEvent);
  CloseHandle(osWrite.hEvent);
  If DLL <> 0 Then
    FreeLibrary(DLL);
  Inherited Destroy;
End;

Function TCustomUSBSerial.EventHandler(Var Msg: TMessage) : Boolean;
Begin
  Result:=False;
  If (Msg.Msg = WM_DEVICECHANGE) And (Msg.WParam = DBT_DEVNODES_CHANGED) Then
  Begin
    If USB And Not Open Then              // if not open, it was disconnected
      Start;                              // try to open it
    If DLLConnected Then
      DLLConnectedPID:=DLLConnect;        // try to reconnect Pocket-CASSY or Mobile-CASSY
    If Assigned(FOnDevNodesChanged) Then
      FOnDevNodesChanged(Self);
  End;
end;

Function TCustomUSBSerial.GetOpen : Boolean;
Begin
  Result:=DLLConnected Or (hFile <> INVALID_HANDLE_VALUE);
End;

Function TCustomUSBSerial.AlreadyOpen : Boolean;
Begin
  Result:=False;
End;

Function TCustomUSBSerial.GetReadEvent : THandle;
Begin
  Result:=osRead.hEvent;
End;

Function TCustomUSBSerial.GetWriteEvent : THandle;
Begin
  Result:=osWrite.hEvent;
End;

Procedure TCustomUSBSerial.Start;
Var Handle                  : THANDLE;
    HidGuid                 : TGUID;
    PnPHandle               : HDEVINFO;
    DevData                 : TSPDevInfoData;
    DeviceInterfaceData     : TSPDeviceInterfaceData;
    FunctionClassDeviceData : PSPDeviceInterfaceDetailData;
    PreparsedData           : DWORD;
    Caps                    : THIDPCaps;
    CapsCount               : WORD;
    ButtonCaps              : THIDPButtonCaps;
    ValueCaps               : THIDPValueCaps;
    Success                 : Boolean;
    DeviceCount             : Integer;
    BytesReturned           : DWORD;
    Attributes              : THIDDAttributes;
    CommTimeouts            : TCommTimeouts;
    DCB                     : TDCB;
Begin
  If Not Open And Not (csDesigning In ComponentState) Then
  Begin
    Handle:=INVALID_HANDLE_VALUE;
    DLLConnected:=False;
    DLLConnectedPID:=0;
    FUSBVersion:=0;
    InReportSize:=0;
    ReadFilePending:=False;
    osRead.Offset:=0;
    osRead.OffsetHigh:=0;
    osWrite.Offset:=0;
    osWrite.OffsetHigh:=0;

    If USB Then
    Begin
      If DLL <> 0 Then
      Begin
        DLLConnectedPID:=DLLConnect;                    // Pocket-CASSY and Mobile-CASSY only with DLL
        DLLConnected:=DLLConnectedPID <> 0;
      End;
      If Not DLLConnected Then                          // no Pocket-CASSY or Mobile-CASSY found
      Begin
        If (HIDDLL = 0) Or (SetupAPIDLL = 0) Then
          Exit;

        HidD_GetHidGuid(HidGuid);
        PnPHandle:=SetupDiGetClassDevs(@HidGuid, Nil, 0, DIGCF_PRESENT or DIGCF_DEVICEINTERFACE);
        If PnPHandle = INVALID_HANDLE_VALUE Then
          Exit;

        DeviceCount:=0;
        Handle:=INVALID_HANDLE_VALUE;
        Repeat
          DeviceInterfaceData.cbSize:=SizeOf(TSPDeviceInterfaceData);
          Success:=SetupDiEnumDeviceInterfaces(PnPHandle, Nil, HidGuid, DeviceCount, DeviceInterfaceData);
          If Success Then  // HID found
          Begin
            DevData.cbSize:=SizeOf(DevData);
            BytesReturned:=0;
            SetupDiGetDeviceInterfaceDetail(PnPHandle, @DeviceInterfaceData, Nil, 0, @BytesReturned, @DevData);
            If (BytesReturned <> 0) And (GetLastError = ERROR_INSUFFICIENT_BUFFER) Then
            begin
              FunctionClassDeviceData:=AllocMem(BytesReturned);
              FunctionClassDeviceData.cbSize:=5;
              If SetupDiGetDeviceInterfaceDetail(PnPHandle, @DeviceInterfaceData, FunctionClassDeviceData, BytesReturned, @BytesReturned, @DevData) Then
              Begin
                FDevicePath:=PChar(@FunctionClassDeviceData.DevicePath);
                If AlreadyOpen Then
                  FDevicePath:='';
              End
              Else
                FDevicePath:='';
              FreeMem(FunctionClassDeviceData);

              Handle:=CreateFile(PChar(FDevicePath), GENERIC_READ or GENERIC_WRITE,
                                                     FILE_SHARE_READ or FILE_SHARE_WRITE,
                                                     nil, OPEN_EXISTING,
                                                     FILE_ATTRIBUTE_NORMAL Or FILE_FLAG_OVERLAPPED, 0);
              If Handle <> INVALID_HANDLE_VALUE Then
              Begin
                Attributes.Size:=SizeOf(THIDDAttributes);
                HidD_GetAttributes(Handle, Attributes);
                If (Attributes.VendorID = VID_LD) And (Attributes.ProductID = PID) Then
                Begin
                  FUSBVersion:=1000*(Attributes.VersionNumber Div 4096 Mod 16)+100*(Attributes.VersionNumber Div 256 Mod 16)+
                               10*(Attributes.VersionNumber Div 16 Mod 16)+(Attributes.VersionNumber Mod 16);
                  (*
                  HidD_GetPreparsedData(Handle, PreparsedData);
                  HidP_GetCaps(PreparsedData, Caps);
                  CapsCount:=1;
                  HidP_GetValueCaps(0,@ValueCaps,CapsCount,PreparsedData);
                  CapsCount:=1;
                  HidP_GetValueCaps(1,@ValueCaps,CapsCount,PreparsedData);
                  CapsCount:=1;
                  HidP_GetButtonCaps(0,@ButtonCaps,CapsCount,PreparsedData);
                  CapsCount:=1;
                  HidP_GetButtonCaps(1,@ButtonCaps,CapsCount,PreparsedData);
                  HidD_FreePreparsedData(PreparsedData);
                  *)
                  HidD_SetNumInputBuffers(Handle,128);  // genug Reserve für Lastspitzen
                  ReadFilePending:=False;
                End
                Else
                Begin
                  CloseHandle(Handle);
                  Handle:=INVALID_HANDLE_VALUE;
                End;
              End;
            End;
          End;
          Inc(DeviceCount);
        Until Not Success Or (Handle <> INVALID_HANDLE_VALUE);
        SetupDiDestroyDeviceInfoList(PnPHandle);

        If Handle = INVALID_HANDLE_VALUE Then
          Exit;
        If UseThreads Then
        Begin
          USBReadThread:=TUSBReadThread.Create(Handle,USBInReportSize,osRead);
          USBWriteThread:=TUSBWriteThread.Create(Handle,USBOutReportSize,osWrite);
        End;
      End
    End
    Else
    Begin
      If Length(FCommPort) > 4 Then                // ab COM10 Serveradressierung nehmen
        FDevicePath:='\\.\'+FCommPort
      Else
        FDevicePath:=FCommPort;
      Handle:=CreateFile(PChar(FDevicePath),GENERIC_READ or GENERIC_WRITE,0, {not shared}
                         Nil, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL,0{template});
      If Handle = INVALID_HANDLE_VALUE Then
        Exit;
      DCB.DCBLength:=SizeOf(DCB);
      If Not GetCommState(Handle,DCB) Or Not GetCommTimeouts(Handle,CommTimeouts) Then
      Begin
        CloseHandle(Handle);                       // Handle is not a communication port
        Exit;
      End;
      CommTimeouts.ReadIntervalTimeout:=MAXDWORD;  // ReadFile kehrt sofort zurück
      CommTimeouts.ReadTotalTimeoutMultiplier:=0;
      CommTimeouts.ReadTotalTimeoutConstant:=0;
      CommTimeouts.WriteTotalTimeoutMultiplier:=0;
      CommTimeouts.WriteTotalTimeoutConstant:=0;
      SetCommTimeouts(Handle,CommTimeouts);

      DCB.BaudRate:=Baudrate;
      DCB.Parity:=Ord(pNone);
      DCB.ByteSize:=8;
      DCB.StopBits:=Ord(sb1_0);
      DCB.Flags:=fBinary Or fDtrControlEnable;
      SetCommState(Handle,DCB);
    End;
    hFile:=Handle;
  End;
end;

Procedure TCustomUSBSerial.Stop;
Begin
  If Open Then
  Begin
    If DLLConnected Then
    Begin
      DLLDisconnect;
      DLLConnected:=False;
      DLLConnectedPID:=0;
    End
    Else
    Begin
      If USB And UseThreads Then
      Begin
        USBReadThread.Free;
        USBWriteThread.Free;
      End;
      CloseHandle(hFile);
    End;
    hFile:=INVALID_HANDLE_VALUE;
    FDevicePath:='';
  End;
End;

Function TCustomUSBSerial.AutoTestDevice : Boolean;
Begin
  Result:=Open;
End;

Procedure TCustomUSBSerial.SetAutoPort(Value : Boolean);
Var Comm : String;
Begin
  If FAutoPort <> Value Then
  Begin
    If Not FAutoPort Then
    Begin
      Screen.Cursor:=crHourGlass;                           // may take some time
      Comm:=FCommPort;
      CommPort:='COM0';                                     // try USB first
      While Not AutoTestDevice And (CommPort[4] < '9') Do   // and COM1 to COM9 next
        CommPort:='COM'+Chr(Ord(CommPort[4])+1);
      If Not Open Then
        FCommPort:=Comm;                                    // not found -> no change
      Screen.Cursor:=crDefault;
    End;
    FAutoPort:=Value;
  End;
End;

Procedure TCustomUSBSerial.SetCommPort(Value : String);
Begin
  If Not AutoPort And (FCommPort <> Value) Then
  Begin
    Stop;
    FCommPort:=Value;
    FUSB:=FCommPort='COM0';
    Start;
  End;
End;

Procedure TCustomUSBSerial.SetUSB(Value : Boolean);
Begin
  If Not AutoPort And (FUSB <> Value) Then
  Begin
    Stop;
    FUSB:=Value;
    If FUSB Then
      FCommPort:='COM0'
    Else
      FCommPort:='';
    Start;
  End;
End;

Procedure TCustomUSBSerial.SetBaudrate(Value : Integer);
Begin
  If FBaudrate <> Value Then
  Begin
    If Not USB Then
      Stop;
    FBaudrate:=Value;
    If Not USB Then
      Start;
  End;
End;

Procedure TCustomUSBSerial.SetUseThreads(Value : Boolean);
Begin
  If FUseThreads <> Value Then
  Begin
    If USB Then
      Stop;
    FUseThreads:=Value;
    If USB Then
      Start;
  End;
End;

Procedure TCustomUSBSerial.SetDLLName(Value : String);
Begin
  If FDLLName <> Value Then
  Begin
    If USB Then
      Stop;
    If DLL <> 0 Then
      FreeLibrary(DLL);
    FDLLName:=Value;
    DLL:=LoadLibrary(PChar(DLLName));
    DLLConnect:=GetProcAddress(DLL,'Connect');
    DLLDisconnect:=GetProcAddress(DLL,'Disconnect');
    DLLWrite:=GetProcAddress(DLL,'Write');
    DLLRead:=GetProcAddress(DLL,'Read');
    If USB Then
      Start;
  End;
End;

Procedure TCustomUSBSerial.SetPID(Value : Integer);
Begin
  If FPID <> Value Then
  Begin
    If USB Then
      Stop;
    FPID:=Value;
    If USB Then
      Start;
  End;
End;

Function TCustomUSBSerial.GetConnectedPID : Integer;
Begin
  Result:=0;
  If Open And USB Then
  Begin
    Result:=PID;
    If DLLConnected Then
      Result:=DLLConnectedPID;
  End;
End;


Procedure TCustomUSBSerial.Write(Buffer : PChar; Length : Integer);
Var OutReport            : TUSBReport;
    OutReportStart,
    OutReportSize,
    BufferStart          : Integer;
    NumberOfBytesWritten : DWORD;
Begin
  If Open Then
    If DLLConnected Then
    Begin
      If (Length > 0) And (DLLWrite(Buffer,Length) = 0) Then
      Begin
        Stop;
        Exit;
      End;
    End
    Else
      If USB Then
      Begin
        If Not FullDuplex Then
        Begin
          If UseThreads Then
          Begin
            InReportSize:=0;
            USBReadThread.InReportLow:=USBReadThread.InReportHigh;
          End
          Else
            HidD_FlushQueue(hFile);
        End;
        BufferStart:=0;
        While Length > 0 Do
        Begin
          OutReport[0]:=#0;                             // default report type
          OutReportSize:=Length;
          If (OutReportSize >= USBOutReportSize) And (Ord(Buffer[BufferStart]) >= USBOutReportSize) Then
          Begin
            OutReportSize:=USBOutReportSize;
            OutReportStart:=1;
          End
          Else
          Begin
            If OutReportSize > USBOutReportSize-1 Then
              OutReportSize:=USBOutReportSize-1;
            OutReport[1]:=Chr(OutReportSize);           // specify non-maximal length
            OutReportStart:=2;
          End;
          MoveMemory(OutReport+OutReportStart,Buffer+BufferStart,OutReportSize);
          Inc(BufferStart,OutReportSize);
          Dec(Length,OutReportSize);
          If UseThreads Then
          Begin
            USBWriteThread.OutReport:=OutReport;
            USBWriteThread.OutReportValid:=True;
            SetEvent(USBWriteThread.osWrite.hEvent);      // release thread
            WaitForSingleObject(osWrite.hEvent,INFINITE); // wait until report send
            If USBWriteThread.Terminated Then
            Begin
              Stop;
              Exit;
            End;
          End
          Else
          Begin
            WriteFile(hFile,OutReport,USBOutReportSize+1,NumberOfBytesWritten,@osWrite);
            If WaitForSingleObject(osWrite.hEvent,500) = WAIT_TIMEOUT Then  // wait until report send
            Begin
              Stop;
              Exit;
            End;
          End;
        End;
      End
      Else
      Begin
        If Not FullDuplex Then
          PurgeComm(hFile,PURGE_RXCLEAR+PURGE_RXABORT);  // Empfangsbuffer komplett leeren
        If Length > 0 Then
          WriteFile(hFile,Buffer^,Length,NumberOfBytesWritten,Nil);
      End;
End;

Function TCustomUSBSerial.Read(Var Buffer; MaxLength : DWORD) : DWORD;
Begin
  Result:=0;
  If Open Then
    If DLLConnected Then
      Result:=DLLRead(Buffer,MaxLength)
    Else
      If USB Then
      Begin
        If InReportSize = 0 Then                        // no old data available --> get new data
        Begin
          If UseThreads Then
          Begin
            If USBInReportsAvailable Then
            Begin
              InReport:=USBReadThread.InReportBuffer[USBReadThread.InReportLow];
              USBReadThread.InReportLow:=(USBReadThread.InReportLow+1) Mod USBInReportCount;
              InReportSize:=Ord(InReport[1]);             // ignore Report Type, get length
              If InReportSize >= USBInReportSize Then     // no valid length in InReport[1]
              Begin
                InReportSize:=USBInReportSize;
                InReportStart:=1;                         // data begins at InReport[1]
              End
              Else
                InReportStart:=2;                         // data begins at InReport[2]
            End;
          End
          Else
          Begin
            If Not ReadFilePending Then
            Begin
              ReadFile(hFile,InReport,USBInReportSize+1,Result,@osRead);
              ReadFilePending:=True;
            End;
            If WaitForSingleObject(osRead.hEvent,10) = WAIT_OBJECT_0 Then
            Begin
              ReadFilePending:=False;                     // ReadFile completed
              InReportSize:=Ord(InReport[1]);             // ignore Report Type, get length
              If InReportSize >= USBInReportSize Then     // no valid length in InReport[1]
              Begin
                InReportSize:=USBInReportSize;
                InReportStart:=1;                         // data begins at InReport[1]
              End
              Else
                InReportStart:=2;                         // data begins at InReport[2]
            End;
          End;
        End;
        If InReportSize > MaxLength Then
          Result:=MaxLength
        Else
          Result:=InReportSize;
        If Result > 0 Then
        Begin
          MoveMemory(@Buffer,InReport+InReportStart,Result);
          Dec(InReportSize,Result);
          Inc(InReportStart,Result);
        End;
      End
      Else
        ReadFile(hFile,Buffer,MaxLength,Result,Nil);
End;


Function TCustomUSBSerial.USBInReportsAvailable : Boolean;
Begin
  Result:=False;
  If Open And USB And UseThreads And Not DLLConnected Then
    Result:=USBReadThread.InReportHigh <> USBReadThread.InReportLow;
End;


Procedure Register;
Begin
  RegisterComponents('Leybold', [TUSBSerial]);
End;


initialization
  HIDDLL:=LoadLibrary('HID.DLL');
  HidD_GetHidGuid:=GetProcAddress(HIDDLL,'HidD_GetHidGuid');
  HidD_GetAttributes:=GetProcAddress(HIDDLL,'HidD_GetAttributes');
  HidD_FlushQueue:=GetProcAddress(HIDDLL,'HidD_FlushQueue');
  HidD_SetNumInputBuffers:=GetProcAddress(HIDDLL,'HidD_SetNumInputBuffers');
  HidD_GetPreparsedData:=GetProcAddress(HIDDLL,'HidD_GetPreparsedData');
  HidD_FreePreparsedData:=GetProcAddress(HIDDLL,'HidD_FreePreparsedData');
  HidP_GetCaps:=GetProcAddress(HIDDLL,'HidP_GetCaps');
  HidP_GetValueCaps:=GetProcAddress(HIDDLL,'HidP_GetValueCaps');
  HidP_GetButtonCaps:=GetProcAddress(HIDDLL,'HidP_GetButtonCaps');
  SetupAPIDLL:=LoadLibrary('SetupAPI.DLL');
  SetupDiGetClassDevs:=GetProcAddress(SetupAPIDLL,'SetupDiGetClassDevsA');
  SetupDiEnumDeviceInterfaces:=GetProcAddress(SetupAPIDLL,'SetupDiEnumDeviceInterfaces');
  SetupDiGetDeviceInterfaceDetail:=GetProcAddress(SetupAPIDLL,'SetupDiGetDeviceInterfaceDetailA');
  SetupDiDestroyDeviceInfoList:=GetProcAddress(SetupAPIDLL,'SetupDiDestroyDeviceInfoList');

finalization
  If HIDDLL <> 0 Then
    FreeLibrary(HIDDLL);
  If SetupAPIDLL <> 0 Then
    FreeLibrary(SetupAPIDLL);

end.
