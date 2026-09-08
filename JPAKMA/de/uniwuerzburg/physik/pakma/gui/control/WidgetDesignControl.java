package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.Point;
import java.awt.Rectangle;
import java.awt.event.MouseEvent;

import javax.swing.JPopupMenu;
import javax.swing.JDialog;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

/**
 * WidgetDesignControl ist die Basisklasse der Controller, die mit
 * Modifiern verbunden sind, die Widgets in der Gr��e �ndern oder
 * verschieben. Dieser hier verschiebt nur.
 *
 * @version $Revision: 1.14 $
 **/

public class WidgetDesignControl extends ControlStrategy {
    private Point origin;
    private Command savedPos;

    public Point getOrigin() {
        return origin;
    }

    public void setOrigin( Point p ) {
        origin = p;
    }

    public int getOriginX() {
        return origin==null?0:origin.x;
    }

    public int getOriginY() {
        return origin==null?0:origin.y;
    }

    public void mousePressed( MouseEvent e ) {
        int button = e.getModifiers();
        boolean left = (button & MouseEvent.BUTTON1_MASK)!=0;
        boolean middle = (button & MouseEvent.BUTTON2_MASK)!=0;
        boolean right = (button & MouseEvent.BUTTON3_MASK)!=0;
        boolean shift = (button & MouseEvent.SHIFT_MASK)!=0;
        origin = null;
        if ( right )
            showContextMenu( e );
        else if ( left ) {
            if ( e.isPopupTrigger() )
                showContextMenu( e );
            else if ( e.getClickCount()>1 ) {
                if ( !showPropertyDialog( e ) )
                    showContextMenu( e );
            } else
                origin = e.getPoint();
        } else if ( e.isPopupTrigger() )
            showContextMenu( e );
    }

    public void mouseReleased( MouseEvent e ) {
        if ( e.getSource() instanceof WidgetModifier ) {
            if ( origin!=null ) {
                WidgetModifier wm = (WidgetModifier)e.getSource();
                Rectangle r = wm.getChildBounds();
                if ( savedPos!=null )
                    savedPos.undo( null );
                wm.getView().execute( getMoveCmd( wm, r ) );
            }
            savedPos = null;
        }
    }

    protected boolean showContextMenu( MouseEvent e ) {
        if ( e.getSource() instanceof Widget ) {
            Widget w = (Widget)e.getSource();
            WidgetModel wm = w.getModel();
            if ( wm!=null && wm.getBoolean( WidgetModel.ATTR_POINTER ) )
                return false;
            JPopupMenu m = (w.getInnermostWidget()).getContextMenu();
            if ( m!=null ) {
                m.show( w, e.getX(), e.getY() );
                return true;
            }
        }
        return false;
    }

    protected boolean showPropertyDialog( MouseEvent e ) {
        if ( e.getSource() instanceof Widget ) {
            Widget w = (Widget)e.getSource();
            if ( w!=null ) {
                JDialog dlg = (w.getInnermostWidget()).getPropertyDialog();
                if ( dlg!=null ) {
                    Point p = w.getLocationOnScreen();
                    int x = (int)p.getX() + e.getX() - dlg.getWidth()/2;
                    int y = (int)p.getY() + e.getY() - dlg.getHeight()/2;
                    dlg.setLocation( x<0?0:x, y<0?0:y );
                    dlg.show();
                    return true;
                } else {
                    // voellig vermurkst: es gibt inzwischen zwei Hierarchien
                    // von Eigenschaftsdialogen. Eine baut auf AbstractDialog
                    // auf (das sind die aelteren Dialoge der PMWidgets) und
                    // die zweite auf PropertyDialog (das sind die neuen, auf
                    // Sheets basierten Dialoge), beide sind inkompatibel
                    // zueinander, weswegen es inzwischen auch eine undurchsichtige
                    // Menge an Erzeugungsmethoden gibt: createPropertyDialog,
                    // getPropertyDialog in diversen Mutationen und noch eine
                    // Schar Hilfsmethoden. Alles nicht mehr schoen, aber eben
                    // ... historisch gewachsen :-(
                    dlg = (w.getInnermostWidget()).createPropertyDialog();
                    if ( dlg!=null ) {
                        // die neuen Dialoge sind einfacher zu handhaben,
                        // flexibler und ausserdem zentrieren sie sich selber
                        dlg.show();
                        return true;
                    }
                }
            }
        }
        return false;
    }

    // Inzwischen ist das ganze Widget-Framework eigentlich voellig im Eimer, da mit der Einfuehrung dieser
    // unsaeglichen TransformableWidget- und AnimWidgetBase-Klassen oder wie die alle wieder heissen,
    // der gemeinsame - sozusagen kanonische - Attributsatz kaputt gemacht wurde und jede Unterklasse nun
    // eigene "Privatsperenzchen" zum Verschieben durchfuehren darf. Das macht das ganze Design letztendlich
    // zunichte... was man an der folgenden Methode zwar nicht ermessen kann, aber wenn man sich das ganze,
    // inzwischen wild gewachsene, Gestruepp der Widget-Hierarchie mit seinen undurchschaubaren Abhaengigkeiten,
    // Controllern, Commands und anderem leider notwendig gewordenen Brimborium ankuckt... dann wird's einem
    // entweder schlecht oder man ist froh, wenn man daran nix aendern muss.
    // SFS - 26.11.02
    protected Command getMoveCmd( WidgetModifier mod, Rectangle rect ) {
        double x, y;
        Widget w = mod.getWidget();
        WidgetModel m = (WidgetModel)w.getModel();
        if ( rect==null ) {
            x = m.getInt( WidgetModel.ATTR_X );
            y = m.getInt( WidgetModel.ATTR_Y );
        } else {
            Point p = rect.getLocation();
            x = p.getX();
            y = p.getY();
        }
        return w.getMoveCommand( m, x, y );
    }
    
    public void mouseDragged( MouseEvent e ) {
        if ( origin==null ) return;
        if ( e.getSource() instanceof WidgetModifier ) {
            WidgetModifier wm = (WidgetModifier)e.getSource();
            if ( savedPos==null ) {
                savedPos = getMoveCmd( wm, null );
                savedPos.execute( null );
            }
            Point p = new Point( e.getPoint() );
            p.x = wm.getX()+(int)(p.getX()-origin.getX());
            p.y = wm.getY()+(int)(p.getY()-origin.getY());
            wm.getPanel().getPlacement().convert( p );
            Rectangle r = new Rectangle( p, wm.getSize() );

            Command cmd = getMoveCmd( wm, wm.getChildBounds( r ) );
            if ( cmd!=null )
                cmd.execute( null );
        }
    }

    public void mouseMoved( MouseEvent e ) {
    }
}
