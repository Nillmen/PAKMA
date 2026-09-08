package de.uniwuerzburg.physik.pakma.gui;

import javax.swing.*;
import java.awt.*;
import de.uniwuerzburg.physik.pakma.util.EventLog;


/** 
 * Ein paar Hilfsroutinen die den Umgang mit Swing-Fenstern etwas
 * vereinfachen
 *
 * (Teile �bernommen von: 1998-99 Marty Hall,
 * //http://www.apl.jhu.edu/~hall/java/)
 *
 * @version $Revision: 1.3 $
 **/

public class WindowUtilities {

    /**
     * Aktiviere das native Look&Feel
     **/
    public static void setNativeLookAndFeel() {
        try {
            UIManager.setLookAndFeel( UIManager
                                      .getSystemLookAndFeelClassName()
                                      );
        } catch( Exception e ) {
            EventLog.out.put( EventLog.WARN, null, 
                              "Error setting native LAF: "+e );
        }
    }

    /**
     * Aktiviere das Java Look&Feel
     **/
    public static void setJavaLookAndFeel() {
        try {
            UIManager.setLookAndFeel( UIManager
                                      .getCrossPlatformLookAndFeelClassName()
                                      );
        } catch( Exception e ) {
            EventLog.out.put( EventLog.WARN, null, 
                              "Error setting Java LAF: "+e );
        }
    }

    /**
     * Eine einfache und schnelle Methode um ein JPanel oder einen
     * anderen Container anzuzeigen. Erzeugt ein JFrame mit dem
     * �bergebenen Container als Inhalt
     *
     * @param content der <code>Container</code> der angezeigt werden
     * soll
     * @param width die gew�nschte Breite des Fensters
     * @param height die gew�nschte H�he des Fensters
     * @param title der Titel des Fensters
     * @param bgColor die Hintergrundfarbe des Fensters
     * @return ein <code>JFrame</code>
     **/
    public static JFrame openInJFrame( Container content,
                                       int width,
                                       int height,
                                       String title,
                                       Color bgColor ) {
        JFrame frame = new JFrame( title );
        frame.setBackground( bgColor );
        content.setBackground( bgColor );
        frame.setSize( width, height );
        frame.setContentPane( content );
        frame.addWindowListener( new ExitListener() );
        frame.setVisible( true );
        return frame;
    }

    /** Uses Color.white as the background color. */

    /**
     * Eine einfache und schnelle Methode um ein JPanel oder einen
     * anderen Container anzuzeigen. Erzeugt ein JFrame mit dem
     * �bergebenen Container als Inhalt. Die Hintergrundfarbe von
     * JFrame und Container wird auf Color.white gesetzt.
     *
     * @param content der <code>Container</code> der angezeigt werden
     * soll
     * @param width die gew�nschte Breite des Fensters
     * @param height die gew�nschte H�he des Fensters
     * @param title der Titel des Fensters
     * @return ein <code>JFrame</code>
     **/
    public static JFrame openInJFrame( Container content,
                                       int width,
                                       int height,
                                       String title ) {
        return openInJFrame( content,
                             width, height,
                             title, Color.white );
    }

    /**
     * Zentriert ein Fenster auf dem Bildschirm
     *
     * @param wnd das zu zentrierende Fenster
     **/
    public static void centerWindow( Window wnd ) {
        Dimension screen = Toolkit.getDefaultToolkit().getScreenSize();
        wnd.pack();
        wnd.setLocation( (int)(screen.getWidth()-wnd.getWidth())/2,
                         (int)(screen.getHeight()-wnd.getHeight())/2 );
    }
}
