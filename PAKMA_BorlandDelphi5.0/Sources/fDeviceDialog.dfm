object DeviceDialog: TDeviceDialog
  Left = 931
  Top = 140
  BorderIcons = [biSystemMenu, biMinimize]
  BorderStyle = bsDialog
  Caption = 'Serielles Gerät hinzufügen'
  ClientHeight = 348
  ClientWidth = 370
  Color = clBtnFace
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -10
  Font.Name = 'MS Sans Serif'
  Font.Style = []
  OldCreateOrder = False
  OnShow = FormShow
  PixelsPerInch = 96
  TextHeight = 13
  object Label10: TLabel
    Left = 17
    Top = 11
    Width = 51
    Height = 13
    Caption = '&Aliasname:'
    FocusControl = eAliasName
  end
  object bok: TButton
    Left = 103
    Top = 317
    Width = 75
    Height = 25
    Caption = 'OK'
    Default = True
    Enabled = False
    TabOrder = 3
    OnClick = Button1Click
  end
  object eAliasName: TEdit
    Left = 106
    Top = 8
    Width = 245
    Height = 21
    TabOrder = 0
    OnChange = eAliasNameChange
  end
  object GroupBox1: TGroupBox
    Left = 8
    Top = 227
    Width = 354
    Height = 81
    Caption = ' Schnittstelleneinstellungen '
    TabOrder = 1
    object Label3: TLabel
      Left = 10
      Top = 24
      Width = 46
      Height = 13
      Caption = 'Baud&rate:'
      FocusControl = cbBaudRate
    end
    object Label4: TLabel
      Left = 10
      Top = 53
      Width = 41
      Height = 13
      Caption = 'Sto&pbits:'
      FocusControl = cbStopBits
    end
    object Label5: TLabel
      Left = 220
      Top = 24
      Width = 48
      Height = 13
      Caption = 'Datenbi&ts:'
      FocusControl = cbDataBits
    end
    object Label6: TLabel
      Left = 220
      Top = 53
      Width = 29
      Height = 13
      Caption = 'Parit&y:'
      FocusControl = cbParity
    end
    object cbDataBits: TComboBox
      Left = 279
      Top = 21
      Width = 70
      Height = 21
      ItemHeight = 13
      TabOrder = 1
      Items.Strings = (
        '5'
        '6'
        '7'
        '8')
    end
    object cbStopBits: TComboBox
      Left = 98
      Top = 50
      Width = 70
      Height = 21
      ItemHeight = 13
      TabOrder = 2
      Items.Strings = (
        '1'
        '1.5'
        '2')
    end
    object cbParity: TComboBox
      Left = 279
      Top = 50
      Width = 70
      Height = 21
      Style = csDropDownList
      ItemHeight = 13
      TabOrder = 3
      Items.Strings = (
        'Keine'
        'Odd'
        'Even'
        'Mark'
        'Space')
    end
    object cbBaudRate: TComComboBox
      Left = 98
      Top = 21
      Width = 70
      Height = 21
      ComProperty = cpBaudRate
      Text = 'Custom'
      Style = csDropDownList
      ItemHeight = 13
      ItemIndex = 0
      TabOrder = 0
    end
  end
  object GroupBox2: TGroupBox
    Left = 8
    Top = 47
    Width = 354
    Height = 171
    Caption = ' Geräteeinstellungen '
    TabOrder = 2
    object Label7: TLabel
      Left = 8
      Top = 82
      Width = 85
      Height = 13
      Caption = '&Initialisierungstext:'
      FocusControl = eInitStr
    end
    object Label9: TLabel
      Left = 10
      Top = 169
      Width = 80
      Height = 13
      Caption = 'Datensatzformat:'
      Enabled = False
      Visible = False
    end
    object Label1: TLabel
      Left = 8
      Top = 24
      Width = 28
      Height = 13
      Caption = '&Firma:'
      FocusControl = eFirma
    end
    object Label2: TLabel
      Left = 8
      Top = 53
      Width = 31
      Height = 13
      Caption = '&Name:'
      FocusControl = eName
    end
    object Label14: TLabel
      Left = 8
      Top = 111
      Width = 86
      Height = 13
      Caption = '&Sendekommando:'
      FocusControl = eSendStr
    end
    object Label16: TLabel
      Left = 8
      Top = 140
      Width = 76
      Height = 13
      Caption = 'A&bfrageintervall:'
      FocusControl = eInterval
    end
    object eInitStr: TEdit
      Left = 98
      Top = 79
      Width = 245
      Height = 21
      TabOrder = 2
    end
    object eDataFormat: TEdit
      Left = 98
      Top = 164
      Width = 245
      Height = 21
      Enabled = False
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWindowText
      Font.Height = -11
      Font.Name = 'MS Sans Serif'
      Font.Pitch = fpFixed
      Font.Style = []
      ParentFont = False
      TabOrder = 5
      Visible = False
    end
    object eFirma: TEdit
      Left = 98
      Top = 21
      Width = 245
      Height = 21
      TabOrder = 0
    end
    object eName: TEdit
      Left = 98
      Top = 50
      Width = 245
      Height = 21
      TabOrder = 1
    end
    object Panel1: TPanel
      Left = 10
      Top = 191
      Width = 339
      Height = 76
      BevelOuter = bvLowered
      TabOrder = 6
      Visible = False
      object Label8: TLabel
        Left = 7
        Top = 7
        Width = 43
        Height = 13
        Caption = 'Hinweis: '
        Enabled = False
      end
      object Label11: TLabel
        Left = 66
        Top = 7
        Width = 254
        Height = 13
        Caption = 'Z = Zahl oder Leerzeichen (Leerzeichen wird ignoriert)'
        Enabled = False
      end
      object Label15: TLabel
        Left = 66
        Top = 22
        Width = 176
        Height = 13
        Caption = '? = Beliebiges Zeichen (wird ignoriert)'
        Enabled = False
      end
      object Label12: TLabel
        Left = 66
        Top = 37
        Width = 176
        Height = 13
        Caption = 'C = Carriagereturn (= Wagenrücklauf)'
        Enabled = False
      end
      object Label13: TLabel
        Left = 66
        Top = 53
        Width = 147
        Height = 13
        Caption = 'L = Linefeed (=Zeilenvorschub)'
        Enabled = False
      end
    end
    object eSendStr: TEdit
      Left = 98
      Top = 108
      Width = 245
      Height = 21
      TabOrder = 3
    end
    object eInterval: TSpinEdit
      Left = 98
      Top = 137
      Width = 70
      Height = 25
      AutoSize = False
      MaxValue = 0
      MinValue = 0
      TabOrder = 4
      Value = 0
    end
  end
  object babbrechen: TButton
    Left = 193
    Top = 318
    Width = 75
    Height = 25
    Cancel = True
    Caption = 'Abbrechen'
    TabOrder = 4
    OnClick = Button2Click
  end
end
