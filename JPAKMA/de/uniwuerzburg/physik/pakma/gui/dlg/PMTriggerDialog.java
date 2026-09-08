package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import javax.swing.border.*;
import java.awt.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

public class PMTriggerDialog extends PMAbstractDialog {
    private WidgetModel wm;
    private JLabel
        label1 = new JLabel( LT( "Beschreibung" ) ),
        label2 = new JLabel( LT( "Taste" ) ),
        label3 = new JLabel( LT( "Nummer" ) ),
        lAusloeser = new JLabel( LT( "Ausloeser1" ) );
    private JTextField
        editBeschreibung = new JTextField( "" );
    private JPanel
        pAllgemein = new JPanel();
    private JRadioButton
        rb1 = new JRadioButton( "1", true ),
        rb2 = new JRadioButton( "2", false ),
        rb3 = new JRadioButton( "3", false ),
        rb4 = new JRadioButton( "4", false );
    private String[] aTaste = {
        "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m",
        "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z"
    };
    private JComboBox
        cbTaste = new JComboBox( aTaste );
    private ButtonGroup
        bgNumber = new ButtonGroup();
    private GridBagLayout
        gblAllgemein = new GridBagLayout(),
        gblTrigger = new GridBagLayout();
    private GridBagConstraints
        c = new GridBagConstraints();
    private Container
        pMain = null;

    /**
     * Die Breiten- und H�henangaben im Konstruktor sind f�r die RadioButtons,
     * die die Gr��e des in JVisEdit angezeigten Symbols darstellen.
     **/
    public PMTriggerDialog( int sWidth, int sHeight,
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

        lAusloeser.setBackground( Color.white );
        lAusloeser.setOpaque( true );

        pAllgemein.setLayout( gblAllgemein) ;
        pAllgemein.setBorder( new TitledBorder( "General options" ) );
        pAllgemein.add( lAusloeser,
                        new GridBagConstraints( 0, 0, 1, 1, 1.0, 0.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.NONE,
                                                insets, 0, 0 ) );
        pAllgemein.add( label1,
                        new GridBagConstraints( 0, 1, 1, 1, 1.0, 0.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.NONE,
                                                new Insets( 20, 5, 0, 5 ), 0, 0 ) );
        pAllgemein.add( editBeschreibung,
                        new GridBagConstraints( 0, 2, 5, 1, 2.0, 0.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.HORIZONTAL,
                                                insets, 0, 0 ) );
        pAllgemein.add( label2,
                        new GridBagConstraints( 0, 3, 1, 1, 1.0, 0.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.NONE,
                                                new Insets( 20, 5, 0, 5 ), 0, 0 ) );
        pAllgemein.add( label3,
                        new GridBagConstraints( 1, 3, 4, 1, 1.0, 0.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.NONE,
                                                new Insets(20, 20, 0, 5), 0, 0 ) );
        pAllgemein.add( cbTaste,
                        new GridBagConstraints( 0, 4, 1, 1, 1.0, 0.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.HORIZONTAL,
                                                new Insets(5, 5, 0, 20), 0, 0 ) );
        pAllgemein.add( rb1,
                        new GridBagConstraints( 1, 4, 1, 1, 0.25, 0.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.NONE,
                                                new Insets(5, 20, 0, 5), 0, 0 ) );
        pAllgemein.add( rb2,
                        new GridBagConstraints( 2, 4, 1, 1, 0.25, 0.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.NONE,
                                                insets, 0, 0 ) );
        pAllgemein.add( rb3,
                        new GridBagConstraints( 3, 4, 1, 1, 0.25, 0.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.NONE,
                                                insets, 0, 0 ) );
        pAllgemein.add( rb4,
                        new GridBagConstraints( 4, 4, 1, 1, 0.25, 0.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.NONE,
                                                insets, 0, 0 ) );
        pAllgemein.add( new JPanel(),
                        new GridBagConstraints( 0, 5, 5, 1, 2.0, 1.0,
                                                GridBagConstraints.NORTHWEST,
                                                GridBagConstraints.BOTH,
                                                insets, 0, 0 ) );

        bgNumber.add( rb1 );
        bgNumber.add( rb2 );
        bgNumber.add( rb3 );
        bgNumber.add( rb4 );
    }

    /**
     * Schreibt die Werte ins Model zur�ck
     **/
    public void getAllValues() {
        wm.setString( PMWidget.ATTR_DESCRIPTION, editBeschreibung.getText() );
        wm.setInt( PMWidget.ATTR_TRIGGER_KEY, cbTaste.getSelectedIndex() );

        if ( rbSizeSmall.isSelected() == true )
            wm.setInt( PMWidget.ATTR_SYMBOL_SIZE, 0 );
        else if ( rbSizeMedium.isSelected() == true )
            wm.setInt(PMWidget.ATTR_SYMBOL_SIZE, 1 );
        else if (rbSizeLarge.isSelected() == true)
            wm.setInt(PMWidget.ATTR_SYMBOL_SIZE, 2 );

        if ( rb1.isSelected() == true )
            wm.setInt( PMWidget.ATTR_TRIGGER_NUMBER, 0 );
        else if ( rb2.isSelected() == true )
            wm.setInt( PMWidget.ATTR_TRIGGER_NUMBER, 1 );
        else if ( rb3.isSelected() == true )
            wm.setInt( PMWidget.ATTR_TRIGGER_NUMBER, 2 );
        else if ( rb4.isSelected() == true )
            wm.setInt( PMWidget.ATTR_TRIGGER_NUMBER, 3 );
        widgetUpdate ( wm );
    }

    /**
     * Liest die Werte aus dem Model und weist sie den GuiElementen zu.
     **/
    public void setAllValues() {
        if ( !(wm.getString( PMWidget.ATTR_DESCRIPTION ) == "") ) {
            editBeschreibung.setText( wm.getString( PMWidget.ATTR_DESCRIPTION ) );
        } else
            editBeschreibung.setText( wm.getDisplayName() );
        
        switch ( wm.getInt( PMWidget.ATTR_SYMBOL_SIZE ) ) {
            case 0: rbSizeSmall.setSelected( true ); break;
            case 1: rbSizeMedium.setSelected( true ); break;
            case 2: rbSizeLarge.setSelected( true ); break;
        }
        switch ( wm.getInt( PMWidget.ATTR_TRIGGER_NUMBER ) ) {
            case 0: rb1.setSelected( true ); break;
            case 1: rb2.setSelected( true ); break;
            case 2: rb3.setSelected( true ); break;
            case 3: rb4.setSelected( true ); break;
        }
        cbTaste.setSelectedIndex( wm.getInt( PMWidget.ATTR_TRIGGER_KEY ) );
    }
}
