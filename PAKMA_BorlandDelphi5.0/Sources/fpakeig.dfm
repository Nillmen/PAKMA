object PAKMAEinstellungenForm: TPAKMAEinstellungenForm
  Left = 341
  Top = 179
  BorderIcons = [biSystemMenu]
  BorderStyle = bsDialog
  Caption = 'PAKMA-Einstellungen'
  ClientHeight = 278
  ClientWidth = 528
  Color = clBtnFace
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -11
  Font.Name = 'MS Sans Serif'
  Font.Style = []
  OldCreateOrder = False
  OnShow = FormShow
  PixelsPerInch = 96
  TextHeight = 13
  object Label1: TLabel
    Left = 26
    Top = 0
    Width = 101
    Height = 13
    Caption = '(nur für diese Sitzung)'
    FocusControl = cmehrerepakmainstanzen
    Visible = False
  end
  object GroupBox1: TGroupBox
    Left = 8
    Top = 8
    Width = 251
    Height = 65
    Caption = ' PAKMA-Window'
    TabOrder = 1
    object rFreiPositionierbar: TRadioButton
      Left = 8
      Top = 16
      Width = 113
      Height = 17
      Caption = '&free positioned'
      Checked = True
      TabOrder = 0
      TabStop = True
      OnClick = rFreiPositionierbarClick
    end
    object rStetsRechtsOben: TRadioButton
      Left = 8
      Top = 40
      Width = 177
      Height = 17
      Caption = '&always at the top right corner'
      TabOrder = 1
      OnClick = rStetsRechtsObenClick
    end
  end
  object babbruch: TButton
    Left = 271
    Top = 247
    Width = 75
    Height = 25
    Anchors = [akLeft, akBottom]
    BiDiMode = bdLeftToRight
    Cancel = True
    Caption = 'Cancel'
    ModalResult = 2
    ParentBiDiMode = False
    TabOrder = 4
    OnClick = babbruchClick
  end
  object bok: TButton
    Left = 183
    Top = 247
    Width = 75
    Height = 25
    Anchors = [akLeft, akBottom]
    Caption = 'OK'
    Default = True
    ModalResult = 1
    TabOrder = 3
    OnClick = bokClick
  end
  object cmehrerepakmainstanzen: TCheckBox
    Left = 8
    Top = -8
    Width = 192
    Height = 17
    Caption = 'Allow some PAKMA-Instances'
    TabOrder = 0
    Visible = False
  end
  object GroupBox2: TGroupBox
    Left = 270
    Top = 8
    Width = 251
    Height = 169
    Caption = 'Colors'
    TabOrder = 2
    object lelementnamen: TLabel
      Left = 8
      Top = 67
      Width = 51
      Height = 13
      Caption = '&El.-Names:'
      OnClick = belementnamenClick
    end
    object belementnamen: TSpeedButton
      Left = 71
      Top = 62
      Width = 44
      Height = 22
      GroupIndex = 1
      Down = True
      Flat = True
      OnClick = belementnamenClick
    end
    object Bevel1: TBevel
      Left = 122
      Top = 6
      Width = 2
      Height = 161
      Shape = bsLeftLine
    end
    object lmarken: TLabel
      Left = 8
      Top = 99
      Width = 27
      Height = 13
      Caption = '&Mark:'
      OnClick = bmarkenClick
    end
    object bmarken: TSpeedButton
      Left = 71
      Top = 94
      Width = 44
      Height = 22
      GroupIndex = 1
      Flat = True
      OnClick = bmarkenClick
    end
    object xfarbe: TGroupBox
      Left = 130
      Top = 14
      Width = 112
      Height = 144
      Caption = 'Line color'
      TabOrder = 0
      object banderefarbe: TSpeedButton
        Left = 8
        Top = 112
        Width = 96
        Height = 24
        Caption = 'Other color'
        Flat = True
        OnClick = banderefarbeClick
      end
      object cgfarbe: TColorGrid
        Left = 8
        Top = 16
        Width = 96
        Height = 96
        ClickEnablesColor = True
        BackgroundEnabled = False
        TabOrder = 0
        OnChange = cgfarbeChange
      end
    end
  end
  object GroupBox3: TGroupBox
    Left = 8
    Top = 80
    Width = 251
    Height = 161
    Caption = 'Color deepth'
    TabOrder = 5
    object Label2: TLabel
      Left = 8
      Top = 112
      Width = 233
      Height = 40
      AutoSize = False
      Caption = 
        'The automatical color deepth change possibly doesn'#39't work on old' +
        ' computers. Then the color deepth has to be set manually  to 8 o' +
        'r 16 bits.'
      WordWrap = True
    end
    object cautofarbtiefe: TCheckBox
      Left = 8
      Top = 16
      Width = 193
      Height = 17
      Caption = 'automatically change color deepth to'
      TabOrder = 0
      OnClick = cautofarbtiefeClick
    end
    object r8bit: TRadioButton
      Left = 26
      Top = 36
      Width = 111
      Height = 17
      Caption = '&8 Bit (256 colors)'
      Enabled = False
      TabOrder = 1
      OnClick = r8bitClick
    end
    object r16bit: TRadioButton
      Left = 26
      Top = 60
      Width = 127
      Height = 17
      Caption = '&16 Bit (65536 colors)'
      Enabled = False
      TabOrder = 2
      OnClick = r8bitClick
    end
    object r24bit: TRadioButton
      Left = 26
      Top = 84
      Width = 159
      Height = 17
      Caption = '&24 Bit (16,8 million colors)'
      Enabled = False
      TabOrder = 3
      OnClick = r8bitClick
    end
  end
  object xFehlerbehandlung: TGroupBox
    Left = 270
    Top = 184
    Width = 251
    Height = 57
    Caption = 'Error treatment in core program'
    TabOrder = 6
    object rUngenaueExceptions: TRadioButton
      Left = 8
      Top = 16
      Width = 241
      Height = 17
      Caption = '&inexact, but fast (floating point processor)'
      TabOrder = 0
    end
    object rGenaueExceptions: TRadioButton
      Left = 8
      Top = 32
      Width = 185
      Height = 17
      Caption = 'exact, but slow (emulation)'
      Checked = True
      TabOrder = 1
      TabStop = True
    end
  end
end
