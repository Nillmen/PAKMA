package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import javax.swing.border.*;
import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.pme.PMInputWidgetModelsVector;

public class PMFunctionDialog extends PMAbstractDialog {
    private WidgetModel wm;
    private JLabel
        label1 =  new JLabel( LT( "Name" ) ),
        label3 = new JLabel( LT( "Description" ) );
    private JTextField
        editName = new JTextField(),
        editFormel = new JTextField(),
        editBeschreibung = new JTextField();
    private JPanel
        pMiscOptions = new JPanel(),
        pFormel = new JPanel();
    private JButton
        btnEingabehilfe = new JButton( LT( "Input assistance" )+"..." );

    // Das Tastenfeld
    private InputAssistancePanel tasten = new InputAssistancePanel();
    private JFrame fTasten = new JFrame( LT( "Input assistance" ) );

    private Container
        pMain = null;

    private JCheckBox
        cbOutput1 = new JCheckBox( LT( "Output in animation" ) );
    private GridBagLayout
        gblMiscOptions = new GridBagLayout();
    private GridBagConstraints
        c = new GridBagConstraints();

    /**
     * Die Breiten- und H�henangaben im Konstruktor sind f�r die RadioButtons,
     * die die Gr��e des in JVisEdit angezeigten Symbols darstellen.
     **/
    public PMFunctionDialog( int sWidth, int sHeight,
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
        Insets insets1 = new Insets( 5, 5, 5, 5 );
        Insets insets2 = new Insets( 0, 5, 5, 5 );
        pMain = this.getMainPane();
        pMain.setLayout( new BoxLayout( pMain, BoxLayout.Y_AXIS ) );
        pMain.add( pMiscOptions );

        // GuiElemente f�r die Formel und Eingabehilfe hinzuf�gen
        pFormel.setBorder(new TitledBorder(LT("Calculation") ));
        pFormel.setLayout(new GridBagLayout());
        pFormel.add( editFormel,
                     new GridBagConstraints( 0, 0, 1, 1, 1.0, 1.0,
                                             GridBagConstraints.NORTHWEST,
                                             GridBagConstraints.HORIZONTAL,
                                             insets1, 0, 0 ) );
        pFormel.add( btnEingabehilfe,
                     new GridBagConstraints( 1, 0, 1, 1, 0.0, 0.0,
                                             GridBagConstraints.NORTHWEST,
                                             GridBagConstraints.NONE,
                                             insets1, 0, 0 ) );
        pMain.add( pFormel );

        c.fill = GridBagConstraints.HORIZONTAL;
        c.insets = insets1;
        c.weightx = 1.0;
        c.weighty = 1.0;
        pMiscOptions.setLayout( gblMiscOptions );
        pMiscOptions.setBorder( new TitledBorder( LT( "General options" ) ) );
        c.gridwidth = GridBagConstraints.REMAINDER;
        c.insets = insets1;
        gblMiscOptions.setConstraints( label1, c );
        pMiscOptions.add( label1 );
        c.gridwidth = GridBagConstraints.REMAINDER;
        c.insets = insets2;
        gblMiscOptions.setConstraints( editName, c );
        pMiscOptions.add( editName );
        c.gridwidth = GridBagConstraints.REMAINDER;
        c.insets = new Insets( 10, 5, 5, 5 );
        gblMiscOptions.setConstraints( label3, c );
        pMiscOptions.add( label3 );
        c.gridwidth = GridBagConstraints.REMAINDER;
        c.insets = insets2;
        gblMiscOptions.setConstraints( editBeschreibung, c );
        pMiscOptions.add( editBeschreibung );
        c.gridwidth = GridBagConstraints.REMAINDER;
        c.insets = insets2;
        gblMiscOptions.setConstraints( cbOutput1, c );
        pMiscOptions.add( cbOutput1 );

        // Eingabehilfe vorbereiten
        addInputAssistance( tasten );
        fTasten.getContentPane().add( tasten );
        fTasten.pack();
        fTasten.setResizable( false );

        // ActionListener f�r die Eingabehilfe hinzuf�gen
        btnEingabehilfe.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                fTasten.setVisible( !fTasten.isVisible() );
                PMInputWidgetModelsVector v = new PMInputWidgetModelsVector( wm );
                tasten.setInputList( v );
                pack();
            }
        });
    }

    /**
     * Schreibt die Werte ins Model zur�ck
     **/
    public void getAllValues() {
        wm.setDisplayName( editName.getText());
        wm.setString( PMWidget.ATTR_FORMULA, editFormel.getText());
        wm.setString( PMWidget.ATTR_DESCRIPTION  , editBeschreibung.getText());
        wm.setInt( PMWidget.ATTR_ANIMATION_VISIBLE , cbOutput1.isSelected() ? 1 : 0);
        if ( rbSizeSmall.isSelected() == true )
            model.setInt( PMWidget.ATTR_SYMBOL_SIZE, 0 );
        else if ( rbSizeMedium.isSelected() == true )
            model.setInt( PMWidget.ATTR_SYMBOL_SIZE, 1 );
        else if ( rbSizeLarge.isSelected() == true )
            model.setInt( PMWidget.ATTR_SYMBOL_SIZE, 2 );
        widgetUpdate( wm );
    }

    /**
     * Liest die Werte aus dem Model und weist sie den GuiElementen zu.
     **/
    public void setAllValues() {
        editName.setText( wm.getDisplayName() );
        editFormel.setText( wm.getString( PMWidget.ATTR_FORMULA ) );
        if ( !(wm.getString( PMWidget.ATTR_DESCRIPTION ) == "") ) {
            editBeschreibung.setText( wm.getString( PMWidget.ATTR_DESCRIPTION ) );
        } else
            editBeschreibung.setText( wm.getDisplayName() );
        cbOutput1.setSelected( (wm.getInt( PMWidget.ATTR_ANIMATION_VISIBLE ) != 0) ? true : false );
        switch ( wm.getInt( PMWidget.ATTR_SYMBOL_SIZE ) ) {
            case 0: rbSizeSmall.setSelected( true ); break;
            case 1: rbSizeMedium.setSelected( true ); break;
            case 2: rbSizeLarge.setSelected( true ); break;
        }
    }

    public void dispose() {
        fTasten.dispose();
        super.dispose();
    }

    public void notifyInputString( String input ) {
        String text = editFormel.getText();
        int caretPos = editFormel.getCaretPosition();
        // Der Text wird an der Caretposition zerschnitten
        String prefix = text.substring( 0, caretPos );
        String postfix = text.substring( caretPos, text.length() );
        // Und die neue Eingabe eingef�gt
        text = prefix + input + postfix;
        editFormel.setText( text );
        // Caret hinter die Eingabe stellen
        editFormel.setCaretPosition( (prefix + input).length() );
        editFormel.requestFocus();
    }
}
