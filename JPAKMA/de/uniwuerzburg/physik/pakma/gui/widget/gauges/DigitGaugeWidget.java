package de.uniwuerzburg.physik.pakma.gui.widget.gauges;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Point;
import java.awt.Rectangle;
import java.util.Observable;
import javax.swing.JPanel;

/**
 *  Diese Klasse repr�sentiert ein digitales Anzeigeinstrument
 **/
public class DigitGaugeWidget extends AbstractGauge {
    final static public String ATTR_DIGIT = "digits";
    final static public String ATTR_DOTPOS = "dotpos";
    final static public String GROUP_DISPLAY = "display";

    // Anzahl der Vor- und Nachkommastellen
    private int vorKommaStellen, nachKommaStellen;
    // Array mit den ben�tigten Digit-Objekten
    private Digit[] digits = null;
    // Breite eines Digits
    private int dWidth;
    // das Panel auf dem sich alles abspielt
    private JPanel panel;

    /**
     * Konstruktor f�r ein DigitGaugeWidget-Objekt
     * @param vorKommaStellen Anzahl der darzustellenden Vorkommastellen
     * einschlie�lich Vorzeichen
     * @param nachKommaStellen Anzahl der darzustellenden Nachkommastellen
     **/
    public DigitGaugeWidget( WidgetModel model,
                             int vorKommaStellen,
                             int nachKommaStellen ) {
        super( model );
        this.vorKommaStellen = vorKommaStellen;
        this.nachKommaStellen = nachKommaStellen;
        // Keinen Layoutmanager
        setLayout( null );
        // Standard Vorder- und Hintergrundfarbe setzen
        setBackground( Color.black );
        setForeground( getColor() );
        // um die Segmente einf�gen zu k�nnen brauchen wir ein Panel
        // (ansonsten gibts st�ndig Fehler beim repaint)
        panel = new JPanel();
        panel.setLayout( null );
        panel.setOpaque( false );
        add( panel );
        setupGUI();
    }

    public DigitGaugeWidget() {
        this( null, 3, 2 );
    }

    public PropertyDialog createPropertyDialog()
		{
			Model model = getModel();
			PropertyDialog pd = super.createPropertyDialog();
			if(pd == null)
				pd = new PropertyDialog(model);
			PropertyDialogSheet s = new DigitGaugeDialogSheet (pd, model.getName());
			pd.addSheet(s, PropertyDialog.FRONT);
			return pd;
		}

//		public AbstractDialog getPropertyDialog( WidgetModel model ) {
//        return new DigitGaugeDialog( model );
//    }
    
    public void update( Observable o ) {
        super.update( o );
        //hier ist die Reihenfolge wichtig - erst group_display dann group_value:
        if ( model.hasGroupChanged( GROUP_DISPLAY ) ) {
            int digits = model.getInt( ATTR_DIGIT, 5 );
            int dotpos = model.getInt( ATTR_DOTPOS, (digits+1)/2 );
            if ( dotpos>digits ) dotpos = digits;
            vorKommaStellen = dotpos;
            nachKommaStellen = digits-dotpos;
            setupGUI();
        }
        if ( model.hasGroupChanged( GROUP_VALUE ) )
            setValue( getValue() );
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        int digits = 5;
        wm.setInt( ATTR_DIGIT, digits );
        wm.setInt( ATTR_DOTPOS, (digits+1)/2 );
        wm.assignGroup( ATTR_DIGIT, GROUP_DISPLAY );
        wm.assignGroup( ATTR_DOTPOS, GROUP_DISPLAY );
        //Damit Farb�nderungen sofort wirksam werden:
        wm.assignGroup( WidgetModel.ATTR_COLOR, GROUP_VALUE );
    }

    protected void setupGUI() {
        if ( digits!=null )
            for ( int i=0; i<digits.length; i++ )
                panel.remove( digits[i] );
        // Mindestens eine Stelle vor dem Komma
        if ( vorKommaStellen <= 0 )
            vorKommaStellen = 1;
        // Keine negative Anzahl von Nachkommastellen
        if ( nachKommaStellen < 0 )
            nachKommaStellen = 0;
        // Breite eines Digits berechnen
        dWidth = getWidth()/(vorKommaStellen + nachKommaStellen);
        digits = new Digit[vorKommaStellen + nachKommaStellen];
        // Alle Digits erzeugen und mit "-" vorbelegen
        for ( int i=0; i<digits.length; i++ ) {
            digits[i] = new Digit( '-', false );
            panel.add( digits[i] );
        }
        resizeDigits();
        // Dezimalpunkt an die richtige Stelle setzen
        digits[vorKommaStellen-1].setDecimalPoint( true );
    }
    
    public Dimension getPreferredSize( int size ) {
        return new Dimension( 100, 50 );
    }

    public void setSize( int w, int h ) {
        super.setSize( w, h );
        panel.setSize( w, h );
        resizeDigits();
    }

    public void setBounds( int x, int y, int w, int h ) {
        super.setBounds( x, y, w, h );
        panel.setBounds( 0, 0, w, h );
        resizeDigits();
    }

    protected void resizeDigits() {
        // (Neue) Breite eines Digits berechnen
        this.dWidth = getWidth()/(vorKommaStellen + nachKommaStellen);
        for ( int i=0; i<digits.length; i++ ) {
            // Richtige Gr��e setzen
            digits[i].setBounds( new Rectangle( i*dWidth, 0, 
                                                dWidth, getHeight() ) );
            digits[i].repaint();
        }
    }

    protected void setValue( double value ) {
        String wStr = String.valueOf( value );
        // Dezimalpunkt suchen...
        int decimalPointPos = wStr.lastIndexOf( '.' );
        // ...und in Vorkommateil...
        String vorKomma = wStr.substring( 0, decimalPointPos );
        // ...und Nachkommateil zerlegen
        String nachKomma = wStr.substring( decimalPointPos+1 );

        // Nachkommastellen k�rzen, falls zu lang
        if ( nachKomma.length()>=nachKommaStellen )
            nachKomma = nachKomma.substring( 0, nachKommaStellen );
        // Nachkommastellen mit Nullen f�llen, falls zu kurz
        if ( nachKomma.length()<nachKommaStellen )
            for ( int i = 0; nachKomma.length() < nachKommaStellen; i++ )
                nachKomma += "0";

        // Vorkommastellen mit Leerzeichen f�llen, falls zu kurz
        if ( vorKomma.length()<vorKommaStellen )
            for ( int i=0; vorKomma.length()<vorKommaStellen; i++ )
                vorKomma = " " + vorKomma;

        // Bei Overflow "E" anzeigen
        if ( vorKomma.length()>vorKommaStellen ) {
            vorKomma = "";
            nachKomma = "";
            for ( int i = 0; i < vorKommaStellen; i++ )
                vorKomma += " ";
            for ( int i = 0; i < nachKommaStellen -1; i++ )
                nachKomma += " ";
            nachKomma += "E";
        }
        // Vor- und Nachkommastellen wieder zusammen setzen
        String readyForDisplay = vorKomma + nachKomma;

        // (Neue) Breite eines Digits berechnen
        this.dWidth = getWidth()/(vorKommaStellen + nachKommaStellen);

        // Die einzelnen Digits zeichnen
        for ( int i=0; i<digits.length; i++ ) {
            // Vordergrundfarbe setzten
            digits[i].setForeground( getColor() );
            // Richtigen Wert setzen
            digits[i].setValue( readyForDisplay.charAt( i ) );
        }
    }
    
        
}
