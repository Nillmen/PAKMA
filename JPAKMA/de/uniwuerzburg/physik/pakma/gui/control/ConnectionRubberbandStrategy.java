package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


/**
 *
 * @version $Revision: 1.6 $
 **/

class ConnectionRubberbandStrategy {
    private ConnectionRubberBandWidget band;
    private PMWidget fromWidget;
    private String fromTerminal;
    private PMWidget toWidget;
    private String toTerminal;

    protected PMWidget getPMWidget( Object comp ) {
        PMWidget pw;

        if ( comp instanceof PMWidgetModifier )
            pw = (PMWidget)(((PMWidgetModifier)comp).getWidget());
        else if ( comp instanceof PMWidget )
            pw = (PMWidget)comp;
        else
            pw = null;
        return pw;
    }

    public ConnectionRubberBandWidget beginRubberband( MouseEvent e ) {
        PMWidget w = getPMWidget( e.getSource() );

        if ( w!=null ) {
            WidgetPanel panel = w.getPanel();

            String key = w.getTerminalAt( e.getPoint() );
            if ( key!=null ) {
                band = new ConnectionRubberBandWidget( (Widget)e.getSource(),
                                                       key );
                panel.removeSelection();
                panel.add( band, -1 );
                fromWidget = w;
                fromTerminal = key;
                dragRubberband( e );
            }
            return band;
        } else
            return null;
    }

    public Command endRubberband( MouseEvent e ) {
        Command cmd = null;
        if ( band!=null ) {
            PMWidget w = getPMWidget( e.getSource() );
            if ( w!=null ) {
                WidgetPanel panel = w.getPanel();
                panel.remove( band );
                band = null;

                if ( toWidget!=null ) {
                    View view = panel.getView();
                    if ( fromWidget.isInputTerminal( fromTerminal ) ) {
                        // falsche Richtung!
                        PMWidget tw = fromWidget;
                        fromWidget = toWidget;
                        toWidget = tw;
                        String tt = fromTerminal;
                        fromTerminal = toTerminal;
                        toTerminal = tt;
                    }
                    String id = (new ConnectionWidget()).getPreferredPanelID();
                    cmd = new CreateConnectionCommand( view.getDocument(),
                                                       id==null?panel.getPanelID():id,
                                                       fromWidget.getModel(),
                                                       fromTerminal,
                                                       toWidget.getModel(),
                                                       toTerminal );
                }
                panel.repaint();
            }
        }
        return cmd;
    }

    public void dragRubberband( MouseEvent e ) {
        if ( band!=null ) {
            PMWidget w = getPMWidget( e.getSource() );
            if ( w!=null ) {
                WidgetPanel c = w.getPanel();
                Point abspos = e.getPoint();
                abspos = new Point( (int)(abspos.getX()+w.getX()),
                                    (int)(abspos.getY()+w.getY()) );
                Component comp = c.getComponentAt( abspos );
                if ( comp!=null && (comp instanceof PMWidget) ) {
                    PMWidget pw = (PMWidget)comp;
                    Point relpos = new Point( (int)(abspos.getX()-pw.getX()),
                                              (int)(abspos.getY()-pw.getY()) );
                    String key = pw.getTerminalAt( relpos );
                    if ( key!=null ) {
                        if ( fromWidget.isInputTerminal( fromTerminal )
                             != pw.isInputTerminal( key ) ) {
                            band.setColor( Color.green );
                            abspos = pw.getTerminal( key );
                            toWidget = pw;
                            toTerminal = key;
                        } else {
                            toWidget = null;
                            band.setColor( Color.red );
                        }
                    }
                    band.setPosition( abspos );
                } else {
                    toWidget = null;
                    band.setPosition( abspos );
                    band.setColor( Color.black );
                }
            }
        }
    }
}
