package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.BorderLayout;
import java.awt.Container;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.util.Vector;

import javax.swing.JButton;
import javax.swing.JDialog;
import javax.swing.JFrame;
import javax.swing.JPanel;
import javax.swing.JTabbedPane;
import javax.swing.event.ChangeEvent;
import javax.swing.event.ChangeListener;

import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;

public class PropertyDialog extends JDialog {
    public final static int FRONT = 1;
    public final static int BACK = 0;

    private Vector sheets = new Vector();
    private Model model = null;
    private JTabbedPane tabbedPane;
    private JButton bInputAss = new JButton( LT( "Input assistance" ) );
    private JFrame fInputAss = null;

    public PropertyDialog( Model model ) {
        this.model = model;
        setTitle( LT( "Properties of " )+model.getName() );

        Container c = getContentPane();
        c.setLayout( new BorderLayout() );
        tabbedPane = new JTabbedPane();
        c.add( tabbedPane, BorderLayout.CENTER );

        // das Fenster soll idealerweise so gross sein, dass die Tabs nur in einer
        // Zeile stehen und nicht gescrollt werden muessen. Siehe auch die ueberschriebene
        // show()-Methode. Dummerweise gibt's das erst ab V 1.4.... Wenn der folgende
        // Block nicht auskommentiert ist, l��t sich JPAKMA nicht mehr mit javac 1.3
        // kompilieren.
        if ( Application.getJavaVersion()>=1400 )
            tabbedPane.setTabLayoutPolicy( JTabbedPane.SCROLL_TAB_LAYOUT );

        // Beim Schlie�en des Dialogs auch evtl. offene Eingabehilfe schlie�en
        addWindowListener(new WindowAdapter(){
            // Wenn dispose() aufgerufen wird
            public void windowClosed( WindowEvent e ) {
                disposeInputAssistance();
            }
            // Wenn Dialog �ber Fensterleiste geschlossen wird
            public void windowClosing( WindowEvent e ) {
                disposeInputAssistance();
            }});

        // Beim Umbl�ttern Input-Knopf aktivieren oder deaktivieren
        tabbedPane.addChangeListener( new ChangeListener() {
            public void stateChanged( ChangeEvent e ) {
                disposeInputAssistance();
                PropertyDialogSheet s = (PropertyDialogSheet)( tabbedPane.getSelectedComponent() );
                //Wenn sheet I.Ass bereitstellt, wird der Knopf aktiviert
                bInputAss.setEnabled( (s.getInputAssistance() != null) );
            }});

        JPanel buttons = new JPanel();
        JButton b = new JButton( LT( "Cancel" ) );
        b.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                dispose();
            }} );
        buttons.add( b );

        b = new JButton( LT( "Ok" ) );
        b.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                saveProperties();
                dispose();
            }} );
        buttons.add( b );

        bInputAss.addActionListener(new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                try {
                    if ( fInputAss.isVisible() )
                        return;
                } catch ( NullPointerException n ) {
                }
                PropertyDialogSheet s = (PropertyDialogSheet)( tabbedPane.getSelectedComponent() );
                fInputAss = s.getInputAssistance();
                fInputAss.show();
            }});

        JPanel p = new JPanel( new TableLayout( "f" ) );
        p.add( bInputAss );
        p.add( buttons );
        c.add( p, BorderLayout.SOUTH );

        pack();
        
        WindowUtilities.centerWindow( this );
    }

    public Model getModel() {
        return model;
    }


    public void addSheet( PropertyDialogSheet sheet ) {
        addSheet( sheet, BACK );
    }

    public void addSheet( PropertyDialogSheet sheet, int location ) {
        if ( sheets.contains( sheet ) )
            return;
        if ( location==FRONT ) {
            sheets.insertElementAt( sheet, 0 );
            tabbedPane.insertTab( sheet.getTitle(), sheet.getIcon(), sheet, "", 0 );
        } else {
            sheets.add( sheet );
            tabbedPane.addTab( sheet.getTitle(), sheet.getIcon(), sheet, "" );
        }
        sheet.loadProperties( getModel() );
        //Wenn sheet I.Ass bereitstellt, wird der Knopf aktiviert
        bInputAss.setEnabled( (sheet.getInputAssistance() != null) );
    }

    protected void saveProperties() {
        for ( int i=0; i<sheets.size(); i++ ) {
            PropertyDialogSheet sheet = (PropertyDialogSheet)sheets.get( i );
            sheet.saveProperties( getModel() );
        }
    }

    private void disposeInputAssistance() {
        try {
            fInputAss.dispose();
        } catch ( NullPointerException e ){
        }
    }

    protected final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }

    public void show() {
        WindowUtilities.centerWindow( this );
        super.show();
    }
}
