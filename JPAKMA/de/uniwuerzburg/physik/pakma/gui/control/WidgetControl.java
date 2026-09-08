package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.event.MouseEvent;

import javax.swing.JPopupMenu;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

/**
 * WidgetControl ist der Controller, der standardm��ig beim Erzeugen
 * eines Widgets mit diesem verbunden wird. Beim Anklicken des Widgets
 * erzeugt dieser Controller den zugeh�rigen Modifier oder zeigt das
 * Kontextmen� an.
 *
 * @version $Revision: 1.13 $
 **/

public class WidgetControl extends ControlStrategy {
    private WidgetModifier wm;

    public void mousePressed( MouseEvent e ) {
        boolean right_btn = (e.getModifiers()&MouseEvent.BUTTON3_MASK)!=0;
        boolean left_btn = (e.getModifiers()&MouseEvent.BUTTON1_MASK)!=0;
        if ( right_btn || e.isPopupTrigger() )
            rightMouseButtonPressed( e );
        else
            leftMouseButtonPressed( e );
    }

    protected void leftMouseButtonPressed( MouseEvent e ) {
        if ( e.getClickCount()>1 )
            rightMouseButtonPressed( e );
        else if ( e.getSource() instanceof Widget ) {
            Widget w = (Widget)e.getSource();
            WidgetPanel c = w.getPanel();
            View v = c.getView();
            SelectionManager sm = v.getSelection();
            sm.clearSelection();
            if ( c.isDesignMode() )
                wm = w.getResizeModifier();
            else {
                WidgetModel m = (WidgetModel)w.getModel();
                if ( m!=null && m.getBoolean( WidgetModel.ATTR_POINTER ) )
                    wm = new PointerModifier( w );
                else
                    wm = null;
            }
            if ( wm != null ) {
                c.add( wm );
                ControlStrategy ctrl = wm.getControl();
                wm.addMouseListener( ctrl );
                wm.addMouseMotionListener( ctrl );
                // wenn das Widget beim Anfassen automatisch in den
                // Vordergrund r�cken soll, dann n�chste Zeile aktivieren:
                //   wm.moveToFront();
                forwardMouseEvent( e, w, wm );
                // Die Idee ist, da� auf Mausklick der Modifier
                // erscheint und durch Ziehen das Widget verschoben
                // werden kann. Da die Maus aber noch gedr�ckt ist,
                // werden alle weiteren Mouse-Events NICHT an den
                // Listener des Modifiers versandt, sondern weiterhin
                // an das Widget. Selbst dann, wenn man an den
                // Modifier ein MOUSE_PRESSED-Event schickt:
                //   wm.processMouseEvent( e );
                sm.addToSelection( wm );
                c.repaint();
            }
            w.requestFocus();
        }
    }

    protected void rightMouseButtonPressed( MouseEvent e ) {
        if ( e.getSource() instanceof Widget ) {
            Widget w = (Widget)e.getSource();
            WidgetPanel c = w.getPanel();
            if ( !c.isDesignMode() )
                return;
            JPopupMenu m = w.getContextMenu();
            if ( m!=null )
                m.show( w, e.getX(), e.getY() );
        }
    }

    public void mouseDragged( MouseEvent e ) {
        if ( wm!=null )
            forwardMouseEvent( e, (Widget)e.getSource(), wm );
    }

    public void mouseMoved( MouseEvent e ) {
        if ( wm!=null )
            forwardMouseEvent( e, (Widget)e.getSource(), wm );
    }

    public void mouseReleased( MouseEvent e ) {
        if ( wm!=null ) {
            forwardMouseEvent( e, (Widget)e.getSource(), wm );
            wm = null;
        }
    }
}
