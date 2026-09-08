package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;


/**
 * EditPathWidgetControl
 *
 * Ist f�r das Editieren von Polygonpunkten verantwortlich.
 * Es k�nnen sowohl bestehende Punkte (hotSpot) ver�ndert,
 * als auch an einer Kante (hotLine) ein neuer Punkt eingef�gt werden.
 *
 * @version $Revision: 1.7 $
 **/

public class EditPathWidgetControl extends WidgetDesignControl {
    private int hotSpot;
    private int hotLine;

    public int getHotSpot() {
        return hotSpot;
    }

    public int getHotLine() {
        return hotLine;
    }

    public void mousePressed( MouseEvent e ) {
        super.mousePressed( e );
        if ( e.getSource() instanceof EditPathModifier ) {
            EditPathModifier epm = (EditPathModifier) e.getSource();
            Widget w = epm.getWidget();
            if ( getOrigin() != null ) {
                hotSpot = epm.getHotSpot( e.getX(), e.getY() );
                hotLine = epm.getHotLine( e.getX(), e.getY() );
            } else {
                hotSpot = -1;
                hotLine = -1;
            }
            if ( (hotSpot == -1) && (hotLine == -1) )
                ( w.getPanel() ).dispatchEvent( EventUtil.reroute( e, epm, w.getPanel() ) );
            //***Punkt einf�gen:
            if ( (hotSpot == -1) && (hotLine > -1) ) {
                Point newPoint = new Point( (int) ( e.getX() + epm.getX() ), (int) ( e.getY() + epm.getY() ) );
                Command cmd = new InsertVertexCommand( epm.getModel(), newPoint, hotLine );
                cmd.execute( null );
                hotSpot = hotLine + 1;
            }
        }
    }

    public void mouseMoved( MouseEvent e ) {
        if ( e.getSource() instanceof EditPathModifier ) {
            EditPathModifier epm = (EditPathModifier) e.getSource();
            epm.getHotLine(e.getX(), e.getY());
            epm.getHotSpot(e.getX(), e.getY());
            epm.repaint();
        }
        else
            super.mouseMoved(e);
    }

    public void mouseDragged( MouseEvent e ) {
        if ( e.getSource() instanceof EditPathModifier ) {
            EditPathModifier epm = (EditPathModifier) e.getSource();
            WidgetModel m = epm.getModel();
            //***Punkt ver�ndern:
            if ( getHotSpot() != -1 ) {
                Point newPoint = new Point( (int) ( e.getX() + epm.getX() ), (int) ( e.getY() + epm.getY() ) );
                epm.getPanel().getPlacement().convert( newPoint );
                //�nderung ins Model schreiben:
                Command cmd = new ReplaceVertexCommand( m, newPoint, getHotSpot() );
                cmd.execute( null );
            }
        }
    }

    public void mouseReleased( MouseEvent e ) {
    }
}
