// Erweiterung von PropertyDialogSheet mit InputAssistance-Unterstuetzung
package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.util.*;
import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import javax.swing.text.*;
import de.uniwuerzburg.physik.pakma.pme.*;

public abstract class PropertyDialogSheetIA extends PropertyDialogSheet
                                            implements InputAssistanceUser
{
    private JTextComponent inputTarget = null;

    public PropertyDialogSheetIA( PropertyDialog owner,  String title, Icon icon ) {
        super( owner, title, icon );
    }

    public PropertyDialogSheetIA( PropertyDialog owner, String title ) {
        super( owner, title );
    }

    public JFrame getInputAssistance() {
        Vector vEingang = new PMWidgetModelsVector( getOwner().getModel().getDocument() );
        return new InputAssistance( this, vEingang );
    }

    public void notifyOfInputString( String input ) {
        if ( inputTarget == null ){
            JComponent comp = getStandardInputTarget();
            if ( comp instanceof JTextComponent )
                inputTarget = (JTextComponent)comp;
            else return;
        }
        String text = inputTarget.getText();
        // Bei keiner Markierung sind beide Werte gleich
        int ss = inputTarget.getSelectionStart();
        int se = inputTarget.getSelectionEnd();
        // Markiertes herausschneiden, falls nichts markiert, wird der Text an der Caretposition getrennt
        String prefix = text.substring( 0, ss );
        String postfix = text.substring( se, text.length() );
        // Und die neue Eingabe eingefuegt
        text = prefix + input + postfix;
        inputTarget.setText(text);
        // Caret hinter die Eingabe stellen
        inputTarget.setCaretPosition( (prefix + input).length() );
        inputTarget.requestFocus();
    }

    public void setInputTarget( JTextComponent t ) {
        this.inputTarget = t;
    }

    public Component add( Component c )	{
        if ( c instanceof Container )
            searchTextComponents( (Container)c );
        return super.add( c );
    }

    // Durchlaufe rekursiv den Container, rufe addListener() fuer alle JTextComponents
    private void searchTextComponents( Container c ) {
        Component[] cArray = c.getComponents();
        for ( int i = 0; i<cArray.length; ++i ) {
            Component comp = cArray[i];
            if ( comp instanceof Container ) {
                searchTextComponents( (Container)comp );
            }
            if ( comp instanceof JTextComponent ){
                addListener( (JTextComponent)comp );
            }
        }
    }

    private void addListener( JTextComponent t ) {
        final JTextComponent textComp = t;
        textComp.addFocusListener (new FocusAdapter(){
            public void focusGained( FocusEvent e ) {
                setInputTarget( textComp );
            }} );
    }
}
