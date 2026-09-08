package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import javax.swing.border.*;
import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

public class PMSteerDialog extends PMAbstractDialog{
    WidgetModel wm;
    private JLabel
        label1 = new JLabel( LT( "Name" ) ),
        label2 = new JLabel( LT( "Description" ) ),
        label3 = new JLabel( LT( "Set relay open, if:" ) );
    private JTextField
        editName = new JTextField(),
        editBeschreibung = new JTextField(),
        editRelais = new JTextField();
    private JPanel
        pAllgemein = new JPanel(),
        pEditFelder = new JPanel(),
        pRadios = new JPanel(),
        pRelais = new JPanel();
    private JRadioButton
        rbBitmuster = new JRadioButton( LT( "Output bit pattern" ), true ),
        rbRelais = new JRadioButton( LT( "Switch relay" ), false );
    private JCheckBox
        cbOutput1 = new JCheckBox( LT( "Output in animation" ) );
    private ButtonGroup
        bgRadios = new ButtonGroup();
    private GridBagLayout
        gblAllgemeinL = new GridBagLayout(),
        gblAllgemeinR = new GridBagLayout();
    private GridBagConstraints
        c = new GridBagConstraints();
    private Container
        pMain = null;

    /**
     * Die Breiten- und H�henangaben im Konstruktor sind f�r die RadioButtons,
     * die die Gr��e des in JVisEdit angezeigten Symbols darstellen.
     **/
    public PMSteerDialog( int sWidth, int sHeight,
                          int mWidth, int mHeight,
                          int lWidth, int lHeight,
                          WidgetModel wm ) {
        super( sWidth, sHeight, mWidth, mHeight, lWidth, lHeight, wm );
        this.wm = wm;
        initMainPane();
        pack();
        setAllValues();
    }

    /**
     * Diese Methode erzeugt die GuiElemente auf dem Haupt-Panel.
     **/
    public void initMainPane() {
        Insets insets = new Insets( 5, 5, 0, 5 );
        pMain = this.getMainPane();
        pMain.setLayout( new BoxLayout( pMain, BoxLayout.Y_AXIS ) );
        pMain.add( pAllgemein );

        pEditFelder.setLayout( gblAllgemeinL );
        pEditFelder.add( label1,
                         new GridBagConstraints( 0, 0, 1, 1, 0.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.NONE,
                                                 insets, 0, 0 ) );
        pEditFelder.add( editName,
                         new GridBagConstraints( 0, 1, 1, 1, 0.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.HORIZONTAL,
                                                 insets, 0, 0 ) );
        pEditFelder.add( label2,
                         new GridBagConstraints( 0, 2, 1, 1, 0.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.NONE,
                                                 new Insets(10, 5, 0, 5), 0, 0 ) );
        pEditFelder.add( editBeschreibung,
                         new GridBagConstraints( 0, 3, 1, 1, 0.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.HORIZONTAL,
                                                 insets, 0, 0 ) );
        pEditFelder.add( cbOutput1,
                         new GridBagConstraints( 0, 4, 1, 1, 0.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.HORIZONTAL,
                                                 insets, 0, 0 ) );
        pEditFelder.add( new JPanel(),
                         new GridBagConstraints( 0, 5, 1, 1, 1.0, 1.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.BOTH,
                                                 insets, 0, 0 ) );

        bgRadios.add( rbBitmuster );
        bgRadios.add( rbRelais );

        pRadios.setLayout( gblAllgemeinR );
        pRadios.add( rbBitmuster,
                     new GridBagConstraints( 0, 0, 1, 1, 0.0, 0.0,
                                             GridBagConstraints.NORTHWEST,
                                             GridBagConstraints.NONE,
                                             new Insets(5, 5, 0, 5), 0, 0 ) );
        pRadios.add( rbRelais,
                     new GridBagConstraints( 0, 1, 1, 1, 0.0, 0.0,
                                             GridBagConstraints.NORTHWEST,
                                             GridBagConstraints.NONE,
                                             new Insets(5, 5, 0, 5), 0, 0 ) );
        pRadios.add( label3,
                     new GridBagConstraints( 0, 2, 1, 1, 1.0, 0.0,
                                             GridBagConstraints.NORTHWEST,
                                             GridBagConstraints.NONE,
                                             new Insets(5, 15, 0, 5), 0, 0 ) );
        pRadios.add( editRelais,
                     new GridBagConstraints( 0, 3, 1, 1, 0.0, 0.0,
                                             GridBagConstraints.NORTHWEST,
                                             GridBagConstraints.HORIZONTAL,
                                             new Insets(5, 15, 0, 5), 0, 0 ) );
        pRadios.add( new JPanel(),
                     new GridBagConstraints( 0, 4, 1, 1, 1.0, 1.0,
                                             GridBagConstraints.NORTHWEST,
                                             GridBagConstraints.BOTH,
                                             new Insets(5, 5, 0, 5), 0, 0 ) );

        pAllgemein.setLayout( new GridLayout( 1, 2, 10, 10 ) );
        pAllgemein.setBorder( new TitledBorder( LT( "General options" ) ) );
        pAllgemein.add( pEditFelder );
        pAllgemein.add( pRadios );

        // ActionListener f�r die RadioButtons erzeugen und hinzuf�gen
        editRelais.setEnabled( rbRelais.isSelected() );

        ActionListener alEnableEditRelais = new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                editRelais.setEnabled( rbRelais.isSelected() );
            }
        };
        rbBitmuster.addActionListener( alEnableEditRelais );
        rbRelais.addActionListener( alEnableEditRelais );
    }

    /**
     * Schreibt die Werte ins Model zur�ck
     **/
    public void getAllValues() {
        wm.setDisplayName( editName.getText());
        wm.setString( PMWidget.ATTR_DESCRIPTION, editBeschreibung.getText() );
        wm.setString ( PMWidget.ATTR_RELAIS_CONDITION, editRelais.getText() );
        wm.setInt( PMWidget.ATTR_ANIMATION_VISIBLE, cbOutput1.isSelected() ? 1 : 0 );

        if ( rbSizeSmall.isSelected() == true )
            model.setInt( PMWidget.ATTR_SYMBOL_SIZE, 0 );
        else if (rbSizeMedium.isSelected() == true)
            model.setInt( PMWidget.ATTR_SYMBOL_SIZE, 1 );
        else if (rbSizeLarge.isSelected() == true)
            model.setInt( PMWidget.ATTR_SYMBOL_SIZE, 2 );
        // to do: Steuermodus muss in SortEngine ausgeslesen werden.
        if ( rbBitmuster.isSelected() == true )
            wm.setInt( PMWidget.ATTR_RELAIS, 0 );
        else if ( rbRelais.isSelected() == true )
            wm.setInt( PMWidget.ATTR_RELAIS, 1 );
        widgetUpdate ( wm );
    }

    /**
     * Liest die Werte aus dem Model und weist sie den GuiElementen zu.
     **/
    public void setAllValues() {
        editName.setText( wm.getDisplayName() );
        if ( !(wm.getString( PMWidget.ATTR_DESCRIPTION ) == "") ) {
            editBeschreibung.setText( wm.getString( PMWidget.ATTR_DESCRIPTION ) );
        } else
            editBeschreibung.setText( wm.getDisplayName() );
        editRelais.setText( wm.getString ( PMWidget.ATTR_RELAIS_CONDITION ) );
        cbOutput1.setSelected( ( wm.getInt( PMWidget.ATTR_ANIMATION_VISIBLE ) != 0) ? true : false );
        switch ( wm.getInt( PMWidget.ATTR_SYMBOL_SIZE ) ) {
            case 0: rbSizeSmall.setSelected( true ); break;
            case 1: rbSizeMedium.setSelected( true ); break;
            case 2: rbSizeLarge.setSelected( true ); break;
        }
        //F�r Steuerung ist PMWidget.ATTR_RELAIS>=2 gedacht
        switch ( wm.getInt( PMWidget.ATTR_RELAIS ) ) {
            case 0: rbBitmuster.setSelected( true ); break;
            case 1: rbRelais.setSelected( true ); break;
        }
        editRelais.setEnabled( rbRelais.isSelected() );
    }
}
