package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;

/**
 * ResizeWidgetStrategy
 *
 * @version $Revision: 1.9 $
 **/

public class ResizeWidgetControl extends WidgetDesignControl {
    private int hotSpot;
    private Command savedPos;
    private Rectangle bounds;
    private Widget prototype;

    public int getHotSpot() {
        return hotSpot;
    }

    public void mousePressed( MouseEvent e ) {
        super.mousePressed( e );
        if ( getOrigin()!=null && e.getSource() instanceof WidgetModifier ) {
            WidgetModifier wm = (WidgetModifier)e.getSource();
            hotSpot = wm.getHotSpot( e.getX(), e.getY() );
        } else
            hotSpot = WidgetModifier.SPOT_NONE;
    }

    protected Command getResizeCmd( WidgetModifier mod, Rectangle rect ) {
        return new ResizeWidgetCommand( mod.getModel(), rect );
    }

    public void mouseDragged( MouseEvent e ) {
        if ( hotSpot==WidgetModifier.SPOT_NONE )
            super.mouseDragged( e );
        else if ( e.getSource() instanceof ResizeModifier ) {
            ResizeModifier rm = (ResizeModifier)e.getSource();
            Point rp = e.getPoint();
            Point ul = new Point(), lr = new Point();
            if ( prototype==null )
                prototype = WidgetFactory.getPrototype( rm.getModel() );
            /*
             * Anfangsposition merken:
             */
            if ( savedPos==null ) {
                savedPos = getResizeCmd( rm, null );
                savedPos.execute( null );
            }
            /* relative �nderung der Mausposition im Vergleich zum
             * letzten Aufruf berechnen:
             */
            Point dp = new Point( rp.x-getOriginX(), rp.y-getOriginY() );
            /* jenachdem an welchem Hotspot "gezogen" wird, �ndern
             * sich Position und/oder Gr��e des
             * Modifikator-Objektes:
             */
            switch ( getHotSpot() ) {
            case WidgetModifier.SPOT_UPPER_LEFT:
                ul.x = rm.getX()+dp.x;
                ul.y = rm.getY()+dp.y;
                lr.x = ul.x+rm.getWidth()-dp.x;
                lr.y = ul.y+rm.getHeight()-dp.y;
                break;
            case WidgetModifier.SPOT_UPPER_RIGHT:
                ul.x = rm.getX();
                ul.y = rm.getY()+dp.y;
                lr.x = ul.x+rm.getWidth()+dp.x;
                lr.y = ul.y+rm.getHeight()-dp.y;
                break;
            case WidgetModifier.SPOT_LOWER_RIGHT:
                ul.x = rm.getX();
                ul.y = rm.getY();
                lr.x = ul.x+rm.getWidth()+dp.x;
                lr.y = ul.y+rm.getHeight()+dp.y;
                break;
            case WidgetModifier.SPOT_LOWER_LEFT:
                ul.x = rm.getX()+dp.x;
                ul.y = rm.getY();
                lr.x = ul.x+rm.getWidth()-dp.x;
                lr.y = ul.y+rm.getHeight()+dp.y;
                break;
            default:
                ul.x = rm.getX()+dp.x;
                ul.y = rm.getY()+dp.y;
                lr.x = ul.x+rm.getWidth();
                lr.y = ul.y+rm.getHeight();
                break;
            }
            /* linke obere und rechte untere Eckepunkte an das
             * Platzierungsraster anpassen:
             */
            rm.getPanel().getPlacement().convert( ul );
            rm.getPanel().getPlacement().convert( lr );
            /* der Ursprungspunkt der relativen Mausbewegung
             * mu� angepa�t werden, da sich evtl. der Ursprung des
             * Objektes bewegt hat:
             */
            Point origin = new Point( rm.getX()+rp.x-ul.x,
                                      rm.getY()+rp.y-ul.y );
            rm.getPanel().getPlacement().convert( origin );
            setOrigin( origin );
            /* Aus der Lage des Modifiers auf die Lage des zugeh�rigen
             * Widgets schlie�en
             */
            bounds = new Rectangle( ul );
            bounds.add( lr );
            bounds = rm.getChildBounds( bounds );
            /* Minimale Gr��e des Widgets beachten
             */
            if ( prototype!=null ) {
                Dimension ms = prototype.getMinimumSize();
                if ( ms!=null ) {
                    double w = Math.max( ms.getWidth(), bounds.getWidth() );
                    double h = Math.max( ms.getHeight(), bounds.getHeight() );
                    bounds.setSize( (int)w, (int)h );
                }
            }
            /* Das Ganze dann an das Resize-Command �bergeben. Fertig.
             */
            if ( bounds.getWidth()>0 && bounds.getHeight()>0 )
                getResizeCmd( rm, bounds ).execute( null );
        }
    }

    public void mouseReleased( MouseEvent e ) {
        if ( hotSpot==WidgetModifier.SPOT_NONE )
            super.mouseReleased( e );
        else if ( e.getSource() instanceof ResizeModifier ) {
            ResizeModifier rm = (ResizeModifier)e.getSource();
            if ( bounds!=null && savedPos!=null ) {
                savedPos.undo( null );
                rm.getView().execute( getResizeCmd( rm, bounds ) );
            }
            savedPos = null;
        }
        prototype = null;
    }
}
