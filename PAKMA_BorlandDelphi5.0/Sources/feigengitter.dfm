object gitterform: Tgitterform
  Left = 470
  Top = 358
  BorderIcons = [biSystemMenu]
  BorderStyle = bsDialog
  Caption = 'Attributes of grid'
  ClientHeight = 193
  ClientWidth = 275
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
  object xfarbe: TGroupBox
    Left = 156
    Top = 8
    Width = 112
    Height = 144
    Caption = 'Grid color'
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
  object GroupBox1: TGroupBox
    Left = 8
    Top = 99
    Width = 139
    Height = 53
    Caption = ' Grid position'
    TabOrder = 1
    object rhinterallenelementen: TRadioButton
      Left = 8
      Top = 16
      Width = 129
      Height = 17
      Caption = '&behind all elements'
      TabOrder = 0
      OnClick = egitterursprungxChange
    end
    object rvorallenelementen: TRadioButton
      Left = 8
      Top = 32
      Width = 129
      Height = 17
      Caption = '&in front of alle elements'
      Checked = True
      TabOrder = 1
      TabStop = True
      OnClick = egitterursprungxChange
    end
  end
  object GroupBox2: TGroupBox
    Left = 8
    Top = 8
    Width = 139
    Height = 89
    Caption = ' Grid'#39's origine and width'
    TabOrder = 2
    object Label1: TLabel
      Left = 8
      Top = 27
      Width = 8
      Height = 13
      Caption = '&x:'
      FocusControl = egitterursprungx
    end
    object Label2: TLabel
      Left = 76
      Top = 27
      Width = 8
      Height = 13
      Caption = '&y:'
      FocusControl = egitterursprungy
    end
    object Label3: TLabel
      Left = 8
      Top = 59
      Width = 31
      Height = 13
      Caption = 'Width:'
      FocusControl = egitterweite
    end
    object egitterursprungx: TSpinEdit
      Left = 20
      Top = 24
      Width = 41
      Height = 25
      AutoSize = False
      MaxValue = 0
      MinValue = 0
      TabOrder = 0
      Value = 0
      OnChange = egitterursprungxChange
    end
    object egitterursprungy: TSpinEdit
      Left = 88
      Top = 24
      Width = 41
      Height = 25
      AutoSize = False
      MaxValue = 0
      MinValue = 0
      TabOrder = 1
      Value = 0
      OnChange = egitterursprungxChange
    end
    object egitterweite: TSpinEdit
      Left = 44
      Top = 56
      Width = 41
      Height = 25
      AutoSize = False
      MaxValue = 9999
      MinValue = 2
      TabOrder = 2
      Value = 10
      OnChange = egitterursprungxChange
    end
  end
  object babbruch: TButton
    Left = 145
    Top = 161
    Width = 75
    Height = 25
    BiDiMode = bdLeftToRight
    Cancel = True
    Caption = 'Cancel'
    ModalResult = 2
    ParentBiDiMode = False
    TabOrder = 3
    OnClick = babbruchClick
  end
  object bok: TButton
    Left = 55
    Top = 161
    Width = 75
    Height = 25
    Caption = 'OK'
    Default = True
    ModalResult = 1
    TabOrder = 4
  end
end
