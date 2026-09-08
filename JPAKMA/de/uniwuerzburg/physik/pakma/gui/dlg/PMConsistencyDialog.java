package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.util.LocalizedStrings;

public class PMConsistencyDialog extends JDialog {
    // Die MainPane des Dialogs, in die die Bedienelemente eingef�gt werden
    // k�nnen
    private JPanel mainPane =  new JPanel();

    // Panel f�r die Standardkn�pfe
    private JPanel pStdButtons = new JPanel( new GridLayout( 2, 1 ) );

    // Panel f�r die Eingabe
    private JPanel pErrors = new JPanel();

    // Alle Labels definieren
    private JLabel lCS = new JLabel( LT( "Circular statements" )+":" );
    private JLabel lTI = new JLabel( LT( "Time inconsistencies" )+":" );
    private JLabel lSE = new JLabel( LT( "Syntax errors")+":" );
    private JLabel lTL = new JLabel( LT( "Value adoption error" )+":" );

    // Die Textfelder definieren
    // Die Textfelder bestimmen die Breite des Dialogs
    private JTextField tCS = new JTextField( 5 );
    private JTextField tTI = new JTextField( 5 );
    private JTextField tSE = new JTextField( 5 );
    private JTextField tTL = new JTextField( 5 );

    // Alle Panels erzeugen
    private JPanel pCS = new JPanel();
    private JPanel pTI = new JPanel();
    private JPanel pSE = new JPanel();
    private JPanel pTL = new JPanel();

    // Standardkn�pfe erzeugen
    private JButton bOk = new JButton( LT( "OK" ) );
    private JButton bHilfe = new JButton( LT( "Help" ) );

    //protected InputAssistancePanel tasten; 

    public PMConsistencyDialog( int iCS, int iTI, int iSE, int iTL ) {
        super();
        setTitle( LT( "Consistency test failed" ) );
        mainPane.setVisible( true );
        setResizable( false );

        bOk.setDefaultCapable( true );
        getRootPane().setDefaultButton( bOk );

        // ActionListener hinzuf�gen
        bOk.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                dispose();
            }} );
        bHilfe.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                // Hier kann ein Methodenaufruf zur Darstellung der Hilfe
                // erfolgen
            }} );

        // Standardkn�pfe in das Panel adden
        pStdButtons.add( bOk );
        pStdButtons.add( bHilfe );

        // Den Rand der mainPane definieren
        //Border border = BorderFactory.createTitledBorder(this.borderTitle);
        //mainPane.setBorder(border);

        // Den Dialog zusammenf�gen
        GridBagLayout gridbag = new GridBagLayout();
        GridBagConstraints c = new GridBagConstraints();
        this.getContentPane().setLayout( gridbag );
        getContentPane().add( mainPane );
        c.anchor = GridBagConstraints.CENTER;
        c.fill = GridBagConstraints.HORIZONTAL;
        gridbag.setConstraints( pStdButtons, c );
        getContentPane().add( pStdButtons );

        WindowUtilities.centerWindow( this );

        //setBorderTitle( LT( "Consistency test" ) );

        // Pane 1 zusammenf�gen
        GridBagLayout gridbag1 = new GridBagLayout();
        GridBagConstraints c1 = new GridBagConstraints();
        c1.anchor = GridBagConstraints.EAST;
        c1.gridwidth = GridBagConstraints.REMAINDER;
        pErrors.setLayout( gridbag1 );
        pCS.add( lCS); 
        pCS.add( tCS );
        gridbag1.setConstraints( pCS, c1 );
        pTI.add( lTI );
        pTI.add( tTI );
        gridbag1.setConstraints( pTI, c1 );
        pSE.add( lSE );
        pSE.add( tSE );
        gridbag1.setConstraints( pSE, c1 );
        pTL.add( lTL );
        pTL.add( tTL );
        gridbag1.setConstraints( pTL, c1 );
        pErrors.add( pCS );
        pErrors.add( pTI );
        pErrors.add( pSE );
        pErrors.add( pTL );

        // Dialog zusammensetzen
        GridBagLayout gridbag3 = new GridBagLayout();
        GridBagConstraints c3 = new GridBagConstraints();
        getMainPane().setLayout( gridbag3 );
        c3.gridwidth = GridBagConstraints.REMAINDER;
        c3.anchor = GridBagConstraints.WEST;
        c3.fill = GridBagConstraints.HORIZONTAL;
        gridbag3.setConstraints( pErrors, c3 );
        getMainPane().add( pErrors );
        c3.anchor = GridBagConstraints.CENTER;
        c3.insets = new Insets( 7, 0, 5, 0 );
        c3.fill = GridBagConstraints.HORIZONTAL;
        pack();
        initializeFields( iCS, iTI, iSE, iTL );
    }

    public void initializeFields( int iCS, int iTI, int iSE, int iTL ) {
        tCS.setText ( String.valueOf( iCS ) );
        tTI.setText ( String.valueOf( iTI ) );
        tSE.setText ( String.valueOf( iSE ) );
        tTL.setText ( String.valueOf( iTL ) );
    }

    /**
     * Diese Methode liefert den Container zur&uuml;ck, in den die konkreten
     * Dialogelemente eingef&uuml;gt werden sollten
     **/
    public Container getMainPane() {
        return mainPane;
    }

    /**
     * Methode zur Internationalisierung
     **/
    public final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }
}
