package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.action.ActionStrategy;
import de.uniwuerzburg.physik.pakma.model.WidgetModel;

/**
 *
 * @see JPopupMenu
 * @version $Revision: 1.12 $
 **/

public class ContextMenu extends JPopupMenu {
    private int width;
    private Point origin = new Point();
    private Component invoker;
    protected Widget widget;

    public ContextMenu( Widget widget ) {
        this.widget = widget;
    }

    public Widget getWidget() {
        return widget;
    }

    public JMenuItem add( String text, ActionStrategy action ) {
        return add( text, action, null );
    }

    public JMenuItem add( String text, ActionStrategy action, Object arg ) {
        JMenuItem item = new ContextMenuItem( this, text, arg );
        item.addActionListener( action );
        super.add( item );
        return item;
    }

    public JMenuItem add( String text, JDialog dlg ) {
        return add( text, new DialogAction( dlg ), null );
    }

    public JMenuItem addCheckBox( String text, String key ) {
        JCheckBoxMenuItem item = new JCheckBoxMenuItem( text );
        item.addItemListener( new CheckBoxListener( widget, key ) );
        WidgetModel wm = widget.getModel();
        if ( wm!=null )
            item.setSelected( wm.getBoolean( key ) );
        super.add( item );
        return item;
    }

    /**
     * Liefert die Position des Popup-Men�s bezogen auf den Screen (!)
     **/
    public Point getOrigin() {
        return origin;
    }

    public void setLocation( int x, int y ) {
        // die Position ist relativ zum Screen und wird nun in das
        // Koordinatensystem des zugeh�rigen Widgets umgerechnet
        Widget w = getWidget();
        Point wpos = w.isVisible()?w.getLocationOnScreen():new Point( 0, 0 );
        origin = new Point( (int)(x-wpos.getX()),
                            (int)(y-wpos.getY()) );
        super.setLocation( x, y );
    }

    protected static class DialogAction extends ActionStrategy {
        protected JDialog dlg = null;

        public DialogAction( JDialog dlg ) {
            this.dlg = dlg;
        }

        public void actionPerformed( ActionEvent e ) {
            if ( dlg!=null )
                dlg.show();
        }
    }

    protected static class CheckBoxListener implements ItemListener {
        protected Widget widget;
        protected String key;

        public CheckBoxListener( Widget widget, String key ) {
            this.widget = widget;
            this.key = key;
        }

        public void itemStateChanged( ItemEvent e ) {
            WidgetModel wm = widget.getModel();
            if ( wm!=null )
                wm.setBoolean( key, e.getStateChange()==ItemEvent.SELECTED );
        }
    }
}
