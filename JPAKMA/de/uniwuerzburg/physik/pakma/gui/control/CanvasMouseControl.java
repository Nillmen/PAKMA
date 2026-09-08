package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

/**
 * CanvasMouseControl behandelt alle Events, die auf dem Canvas
 * (WidgetPanel) auftreten.
 *
 * @version $Revision: 1.17 $
 **/

public class CanvasMouseControl extends ControlStrategy {
    private Point origin;
    private WidgetModel model;
    private Widget proto;

    public void mousePressed( MouseEvent e ) {
        if ( e.getSource() instanceof WidgetPanel ) {
            WidgetPanel c = (WidgetPanel)e.getSource();
            if ( c.getSelection()!=null ) {
                c.removeSelection();
                c.repaint();
            }

            int button = e.getModifiers();
            boolean left = (button & MouseEvent.BUTTON1_MASK)!=0;
            boolean middle = (button & MouseEvent.BUTTON2_MASK)!=0;
            boolean right = (button & MouseEvent.BUTTON3_MASK)!=0;
            boolean ctrl = (button & MouseEvent.CTRL_MASK)!=0;

            if ( right || (left && ctrl) )
                rightMouseButtonPressed( e );
            origin = e.getPoint();
            c.requestFocus();
        }
    }

    public void mouseClicked( MouseEvent e ) {
        if ( origin==null )
            return;

        int button = e.getModifiers();
        boolean left = (button & MouseEvent.BUTTON1_MASK)!=0;

        if ( left && model==null && e.getSource() instanceof WidgetPanel ) {
            WidgetPanel panel = (WidgetPanel)e.getSource();
            View view = panel.getView();
            Object tool = view.getAttribute( View.VIEW_ATTR_TOOL );
            if ( tool!=null && tool instanceof Widget ) {
                proto = (Widget)tool;
                String id = proto.getPreferredPanelID();
                if ( id==null )
                    id = panel.getPanelID();
                view.execute( new CreateWidgetCommand( e.getPoint(),
                                                       view.getDocument(),
                                                       proto, id ) );
            } else
                proto = null;
        }
        origin = null;
    }

    public void mouseReleased( MouseEvent e ) {
        model = null;
        proto = null;
    }

    protected void rightMouseButtonPressed( MouseEvent e ) {
        if ( e.getSource() instanceof WidgetPanel ) {
            WidgetPanel p = (WidgetPanel)e.getSource();
            JPopupMenu m = p.getContextMenu();
            if ( m!=null )
                m.show( p, e.getX(), e.getY() );
        }
    }

    public void mouseDragged( MouseEvent e ) {
        int button = e.getModifiers();
        boolean left = (button & MouseEvent.BUTTON1_MASK)!=0;

        WidgetPanel panel = (WidgetPanel)e.getSource();
        View view = panel.getView();
        if ( view!=null ) {
            Object o = view.getAttribute( View.VIEW_ATTR_TOOL );
            if ( o!=null && o instanceof Widget )
                proto = (Widget)o;
            else
                return;
        } else
            return;

        if ( left && model==null ) {
            if ( proto.isResizeable() ) {
                CreateWidgetCommand cmd =
                    new CreateWidgetCommand( e.getPoint(),
                                             view.getDocument(),
                                             proto, panel.getPanelID() );
                view.execute( cmd );
                model = cmd.getModel();
            }
        }
        if ( model!=null ) {
            Rectangle r = new Rectangle( e.getPoint() );
            r.add( origin );
            if ( proto!=null ) {
                Dimension ms = proto.getMinimumSize();
                if ( ms!=null ) {
                    double w = Math.max( ms.getWidth(), r.getWidth() );
                    double h = Math.max( ms.getHeight(), r.getHeight() );
                    r.setSize( (int)w, (int)h );
                }
            }
            // etwas mi�brauchtes initializeModel:
            proto.initializeModel( model, r.getLocation(), r.getSize() );
        }
    }

    public void mouseMoved( MouseEvent e ) {
    }
}
