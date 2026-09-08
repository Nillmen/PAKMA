package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import javax.swing.border.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.LocalizedStrings;

/**
 *
 * Basis fuer Orts- und Farbdialoge
 *
 **/
abstract public class AbstractDialog extends JDialog implements InputAssistanceUser {
    // Die MainPane des Dialogs, in die die Bedienelemente eingefuegt werden
    // koennen
    private JPanel mainPane =  new JPanel();

    // Panel fuer die Standardknoepfe
    private JPanel pStdButtons = new JPanel( new GridLayout( 3, 1 ) );

    // Standardknoepfe erzeugen
    private JButton bOk = new JButton( LT( "OK" ) );
    private JButton bAbbrechen = new JButton( LT( "Cancel" ) );
    private JButton bHilfe = new JButton( LT( "Help" ) );

    protected InputAssistancePanel inputAssistance = null;
    protected Widget widget = null;
    protected WidgetModel model = null;

    public AbstractDialog( WidgetModel model ) {
        super();
        this.model = model;
        this.widget = WidgetFactory.getPrototype( model );
        mainPane.setVisible(true);
        setTitle( LT( "Properties of " )+model.getName() );
        bOk.setDefaultCapable(true);
        getRootPane().setDefaultButton(bOk);

        // ActionListener hinzufuegen
        bOk.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                getAllValues();
                dispose();
            }} );
        bAbbrechen.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                refuseAllValues();
                dispose();
            }} );
        bHilfe.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                // Hier kann ein Methodenaufruf zur Darstellung der Hilfe
                // erfolgen
            }} );

        // Standardknoepfe in das Panel adden
        pStdButtons.add( bOk );
        pStdButtons.add( bAbbrechen );
        pStdButtons.add( bHilfe );

        // Den Rand der mainPane definieren
        //Border border = BorderFactory.createTitledBorder(this.borderTitle);
        //mainPane.setBorder(border);

        // Den Dialog zusammenfuegen
        GridBagLayout gridbag = new GridBagLayout();
        GridBagConstraints c = new GridBagConstraints();
        this.getContentPane().setLayout( gridbag );
        getContentPane().add( mainPane );
        c.anchor = GridBagConstraints.CENTER;
        c.fill = GridBagConstraints.HORIZONTAL;
        gridbag.setConstraints( pStdButtons, c );
        getContentPane().add( pStdButtons );

        // LOL... so soll man es natuerlich nicht machen :-) Aber da diese Dialog sowieso
        // ueberarbeitet werden (dringend notwendig), hier ein quick'n'dirty hack:
        // die PM-Dialoge fluppern beim Oeffnen auf dem Bildschirm hin und her, weil sie
        // offensichtlich sich selbst positionieren... deswegen wird das hier unterbunden.
        if ( !(this instanceof PMAbstractDialog) )
            WindowUtilities.centerWindow( this );
        
        // das Fenster in der Groesse zu fixieren funktioniert nur unter Windows
        // korrekt, unter Linux sind die Dialoge unbenutzbar. Die Frage ist
        // zwar, ob das nun ein Bug in der VM-Implementierung ist oder ob das
        // setResizable() hier grundsaetzlich ein Problem darstellt. Der
        // qnd-Workaround ist: nur unter Windows setResizable() aufrufen ;)
        //
        // Wahrscheinlicher erscheint mir allerdings, dass dieser Effekt nur
        // auftritt, weil die AbstractDialog-Hierarchie irgendwo zuviele Leichen
        // im Keller hat. Das laesst sich nun leider nicht mehr einfach aendern,
        // weil schon viel zu viele Dialoge erzeugt wurden und dabei zu wenig
        // Wert auf konsistente Vererbung gelegt wurde.
        //
        // Richtig gewesen waere:
        // - die in JDialog bereits vorhandene (!) Methode dialogInit() zu
        //   ueberschreiben und dort eine abstrakte Methode aufzurufen, z.B.
        //   buildDialog()
        // - das Erzeugen der Elemente wird dann aus den Konstruktoren in die
        //   buildDialog()-Methode verlagert
        // - dadurch wird centerWindow() im Konstruktor dann auch NACH dem
        //   Erzeugen aller Elemente aufgerufen und nicht wie es jetzt
        //   passiert davor (was Unsinn ist)
        // - schliesslich und endlich erhaelt man damit auch eine wartbare
        //   Hierarchie und keinen Spaghetticode
        // - das nun nachtraeglich zu aendern kostet Zeit und Nerven :(
        try {
            if ( System.getProperty( "os.name", "Wind" ).indexOf( "Wind" )>=0 )
                setResizable( false );
        } catch ( Exception ex_os ) {
        }
    }

    protected JPanel createSubPanel( String text ) {
        JPanel p = new JPanel();
        p.setBorder( new TitledBorder( LT( text ) ) );
        p.setLayout( new GridBagLayout() );
        return p;
    }

    /**
     * Eingangsdaten in die Textfelder schreiben:
     **/
    public void initializeFields() {
    }

    public final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }

    /**
     * Diese Methode liefert den Container zurueck, in den die konkreten
     * Dialogelemente eingefuegt werden sollten
     **/
    public Container getMainPane() {
        return mainPane;
    }

    public void addInputAssistance( InputAssistancePanel ia ) {
        inputAssistance = ia;
        ia.setOwner( this );
    }

    /**
     * Hier wird der Dialog von einer Eingabe eines externen Panels
     * benachrichtigt Wird zur Zeit nur von Tastenfeld genutzt Eine erbende
     * Klasse sollte diese Methode ueberschreiben
     *
     * @param input Der Eingabe-String
     **/
    public void notifyInputString( String input ) {
    }

    /**
     * Seit der Vereinigung der doppelten Klassen InputAssistance und Tastenfeld
     * landen die Eingaben hier und nicht in notifyInputString(), daher diese
     * Weiterleitung.
     **/
    public void notifyOfInputString( String s ) {
        notifyInputString( s );
    }

    // siehe notifyOfInputString()
    public JComponent getStandardInputTarget() {
        return null;
    }
    
    /**
     * Teste ob ein String in eine Zahl (Integer, Double oder Float)
     * umgewandelt werden kann
     *
     * @param s Zu testender String
     * @return Zeigt Erfolg oder Mi�erfolg an
     **/
    public boolean isNumberConvertable( String s ) {
        try {
            Integer.parseInt( s );
            return true;
        } catch ( NumberFormatException e ) {
        }

        try {
            Double.parseDouble( s );
            return true;
        } catch ( NumberFormatException e ) {
        }

        try {
            Float.parseFloat( s );
            return true;
        } catch ( NumberFormatException e ) {
        }

        return false;
    }

    public static final boolean isIntConvertable( String s ) {
        try {
            Integer.parseInt( s );
            return true;
        } catch ( NumberFormatException e ) {
            return false;
        }
    }

    public static final boolean isDoubleConvertable( String s ) {
        try {
            Double.parseDouble( s );
            return true;
        } catch( NumberFormatException e ) {
            return false;
        }
    }

    public static final boolean isFloatConvertable( String s ) {
        try {
            Float.parseFloat( s );
            return true;
        } catch( NumberFormatException e ) {
            return false;
        }
    }

    /**
     * Diese Methode wird vom ActionListener des OK-Buttons aufgerufen
     * Hier koennen alle eingegebene Werte ausgelesen werden,
     * und entsprechende Methoden aufgerufen werden
     **/
    abstract public void getAllValues();

    /**
     * Hier koennen Aenderungen rueckgaengig gemacht werden, die gemacht
     * wurden, waehrend der Dialog geoeffnet war und daraufhin Abbrechen
     * gedrueckt wurde
     **/
    public void refuseAllValues() {
    }

    public WidgetModel getModel() {
        return model;
    }

    public void setBorderTitle( String borderTitle ) {
        Border border = BorderFactory.createTitledBorder( borderTitle );
        mainPane.setBorder( border );
    }

    public void setMainTitle( String mainTitle ) {
        setTitle( mainTitle );
    }
}

