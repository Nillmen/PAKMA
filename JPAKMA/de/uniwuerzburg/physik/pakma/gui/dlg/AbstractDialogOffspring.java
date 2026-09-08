package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;

import javax.swing.JFrame;
import javax.swing.text.JTextComponent;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.pme.*;

/**
*
* Basis f�r Orts- und Farbdialoge
* mit Instanz des Tastenfeldes.
* Button o.�. zum Aufruf (show) des Tastenfeldes muss in
* den abgeleiteten Dialogen hinzugef�gt werden.
*
* Ausserdem liest diese Klasse den Vector des physikalischen
* Modells ein und setzt ihn in die entsprechende Liste des
* Tastenfelds.
*
*/

abstract public class AbstractDialogOffspring extends AbstractDialog
{
    // Das Tastenfeld:
    protected JFrame fTasten = new JFrame( LT( "Input assistant" ) );
    protected InputAssistancePanel tasten = null;
    // Eingabefeld das z.Zt den Focus hat, oder als letztes hatte. Hier
    // gehen alle Eingaben vom Tastenfeld hin:
    protected JTextComponent activeTextComponent = null;

    public AbstractDialogOffspring( WidgetModel model ) {
        super( model );
        //setModal( true );	//klappt leider nicht, wg. Tastenfeld (s.u.)
        // Das Tastenfeld:
        addInputAssistance( tasten = new InputAssistancePanel() );
        fTasten.getContentPane().add(tasten);
        fTasten.pack();
        fTasten.setResizable( false );
        //WindowListener f�r Tastenfeld:
        fTasten.addWindowListener( new WindowAdapter() {
            public void windowActivated(WindowEvent e) {
                //setModal( false );	//klappt leider nicht
            }
            public void windowDeactivated(WindowEvent e) {
                //setModal( true );	//klappt leider nicht
            }
        } );
        //Der Vector des physikalischen Modells:
        tasten.setInputList( new PMWidgetModelsVector( model.getDocument() ) );
    }
  
    public void notifyInputString( String input ) {
        if ( activeTextComponent == null )
            return;
        String text = activeTextComponent.getText();
        int caretPos = activeTextComponent.getCaretPosition();
        // Der Text wird an der Caretposition zerschnitten
        String prefix = text.substring( 0, caretPos );
        String postfix = text.substring( caretPos, text.length() );
        // Und die neue Eingabe eingef�gt
        text = prefix + input + postfix;
        activeTextComponent.setText( text );
        // Caret hinter die Eingabe stellen
        activeTextComponent.setCaretPosition( (prefix + input).length() );
        activeTextComponent.requestFocus();
    }
  
    public void dispose() {
        fTasten.dispose();
        super.dispose();
    }
  
    protected String changeStringToDeg( String s ) {
        double winkel = 0.0;
        try {
            winkel = Double.parseDouble( s );
        } catch( NumberFormatException e ) {
            s = "("+s+")*180/PI";
            return s;
        }
        winkel = Math.toDegrees( winkel );
        return String.valueOf( winkel );
    }

    protected String changeStringToRad( String s ) {
        double winkel = 0.0;
        try {
            winkel = Double.parseDouble( s );
        } catch( NumberFormatException e ) {
            s = "("+s+")*PI/180";
            return s;
        }
        winkel = Math.toRadians( winkel );
        return String.valueOf( winkel );
    }
}
