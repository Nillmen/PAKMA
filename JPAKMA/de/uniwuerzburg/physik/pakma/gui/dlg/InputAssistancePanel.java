//
//  InputAssistancePanel.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Wed Jun 30 2004.
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//

// Diese Klasse ist aus der Zusammenf�hrung der Klassen Tastenfeld und
// InputAssistance entstanden und ersetzt die Klasse Tastenfeld.

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;


public class InputAssistancePanel extends JPanel {
    // Dummy-Empf�nger
    private final static InputAssistanceUser DUMMY_OWNER = new DummyOwner();

    // Vector der die Funktionseintr�ge enth�lt
    private Vector vFunktionen = new Vector();
    private Vector vFunktionenStrings = new Vector();

    // Vector fuer die Eingangs-Liste
    private Vector vEingang = new Vector();
  
    // Liste mit den vorhandenen Funktionen
    private JList lFunktionen = new JList();

    // Liste mit den vorhandenen Eing�ngen
    private JList lEingang = new JList();

    // Hier werden die Eingaben mit notifyOfInputString hingeschickt
    private InputAssistanceUser owner;

    // Kn�pfe
    private JButton bFunktionen, bEingang;

    public InputAssistancePanel() {
        this( null );
    }

    public InputAssistancePanel( InputAssistanceUser o ) {
        this( o, null );
    }

    public InputAssistancePanel( InputAssistanceUser o, Vector EingangsListe ) {
        setOwner( o );

        // Listen initialisieren
        addFunktionenPaar( "sin", "sin(" );
        addFunktionenPaar( "cos", "cos(" );
        addFunktionenPaar( "tan", "tan(" );
        addFunktionenPaar( "arcsin", "arcsin(" );
        addFunktionenPaar( "arccos", "arccos(" );
        addFunktionenPaar( "arctan", "arctan(" );
        addFunktionenPaar( "exp", "exp(" );
        addFunktionenPaar( "ln", "ln(" );
        addFunktionenPaar( "e", "E" );
        addFunktionenPaar( "Pi", "PI" );

        lFunktionen.setVisibleRowCount( 5 );
        lFunktionen.setSelectionMode( ListSelectionModel.SINGLE_SELECTION );
        lFunktionen.setListData( vFunktionen );
        lFunktionen.setSelectedIndex( 0 );
        lFunktionen.addMouseListener( new MouseAdapter(){
            public void mouseClicked(MouseEvent e){
                if ( e.getClickCount() == 2 ) {
                    int index = lFunktionen.getSelectedIndex();
                    owner.notifyOfInputString( (String)vFunktionenStrings.elementAt( index ) );
                }
            }});

        lEingang.setVisibleRowCount( 5 );
        lEingang.setSelectionMode( ListSelectionModel.SINGLE_SELECTION );
        lEingang.addMouseListener( new MouseAdapter(){
            public void mouseClicked(MouseEvent e){
                if ( e.getClickCount() == 2 ) {
                    owner.notifyOfInputString( (String)lEingang.getSelectedValue() ); 
                }
            }});

        // FunktionsPanel zusammenbauen
        bFunktionen = new JButton( LT( "Insert" ) );
        bFunktionen.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                int index = lFunktionen.getSelectedIndex();
                owner.notifyOfInputString((String)vFunktionenStrings.elementAt(index));
            }});
        JPanel pFunktionen = new JPanel( new TableLayout( "f" ) );
        pFunktionen.setBorder( BorderFactory.createTitledBorder( LT( "Functions" ) ) );
        pFunktionen.add( new JScrollPane( lFunktionen ) );
        pFunktionen.add( bFunktionen );

        // EingangsPanel zusammenbauen
        bEingang = new JButton( LT( "Insert" ) );
        bEingang.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                owner.notifyOfInputString((String)lEingang.getSelectedValue());
            }});
        JPanel pEingang = new JPanel( new TableLayout( "f" ) );
        pEingang.setBorder( BorderFactory.createTitledBorder( LT ( "Inputs" ) ) );
        pEingang.add( new JScrollPane( lEingang ) );
        pEingang.add( bEingang );

        // Klammerntasten vorbereiten
        JButton bKlammerAuf = new IAButton( "(" );
        JButton bKlammerZu  = new IAButton( ")" );
        JPanel pKlammern = new JPanel( new GridLayout( 1, 2 ) );
        int w = (int)(bKlammerAuf.getPreferredSize().getWidth() * 0.5);
        int h = (int) bKlammerAuf.getPreferredSize().getHeight();
        Dimension d = new Dimension( w, h );
        bKlammerAuf.setPreferredSize( d );
        bKlammerZu.setPreferredSize( d );
        bKlammerAuf.setMargin( new Insets( 0, 0, 0, 0 ) );
        bKlammerZu.setMargin( new Insets( 0, 0, 0, 0 ) );
        pKlammern.add( bKlammerAuf );
        pKlammern.add( bKlammerZu );

        // Zahlenknoepfe in das Panel adden
        JPanel pZahlen = new JPanel( new TableLayout( "ffff" ) );
        pZahlen.setBorder( BorderFactory.createTitledBorder( LT ( "Number pad") ) );
        pZahlen.add( new IAButton( "7" ) );
        pZahlen.add( new IAButton( "8" ) );
        pZahlen.add( new IAButton( "9" ) );
        pZahlen.add( new IAButton( "+" ) );
        pZahlen.add( new IAButton( "4" ) );
        pZahlen.add( new IAButton( "5" ) );
        pZahlen.add( new IAButton( "6" ) );
        pZahlen.add( new IAButton( "-" ) );
        pZahlen.add( new IAButton( "1" ) );
        pZahlen.add( new IAButton( "2" ) );
        pZahlen.add( new IAButton( "3" ) );
        pZahlen.add( new IAButton( "*" ) );
        pZahlen.add( pKlammern );
        pZahlen.add( new IAButton( "0" ) );
        pZahlen.add( new IAButton( "." ) );
        pZahlen.add( new IAButton( "/" ) );

        // Frame zusammenbauen
        setLayout( new TableLayout( "ccc" ) );
        add( pZahlen );
        add( pFunktionen );
        add( pEingang );

        setInputList( EingangsListe );
    }

    public void setOwner( InputAssistanceUser owner ) {
        this.owner = owner==null?DUMMY_OWNER:owner;
    }

    /**
     * Setzt die Liste der Eingangswerte
     * PS: das sollte man mal �berarbeiten, hier wird die �bergebene Liste
     * ver�ndert.
     **/
    public void setInputList( Vector list ) {
        vEingang.clear();
        if ( list!=null )
            vEingang = list;
        boolean leer = (vEingang.size()==0);
        if ( leer ) {
            vEingang.add( LT( "No entries") );
        }
        lEingang.setListData( vEingang );
        lEingang.setSelectedIndex( 0 );
        lEingang.setEnabled( !leer );
        bEingang.setEnabled( !leer );
    }

    /**
     * Zum Initialisieren der Funktionenliste mit angezeigten
     * und ausgegeben Strings
     **/
    private void addFunktionenPaar( String anzeige, String ausgabe ) {
        if ( vFunktionen==null || vFunktionenStrings==null )
            return;
        vFunktionen.add( anzeige );
        vFunktionenStrings.add( ausgabe );
    }

    protected final static String LT( String text ) {
        return Application.LT( text );
    }

    private class IAButton extends JButton implements ActionListener {
        private String msg;

        public IAButton( String label ) {
            this( label, label );
        }

        public IAButton( String label, String msg ) {
            super( label );
            this.msg = msg;
            addActionListener( this );
        }

        public void actionPerformed( ActionEvent e ) {
            owner.notifyOfInputString( msg );
        }
    }

    private static class DummyOwner implements InputAssistanceUser {
        public void notifyOfInputString( String s ) { }
        public JComponent getStandardInputTarget() { return null; }
    }    
}
