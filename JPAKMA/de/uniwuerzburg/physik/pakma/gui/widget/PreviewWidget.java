package de.uniwuerzburg.physik.pakma.gui.widget;

import java.util.*;
import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;

abstract public class PreviewWidget extends LabeledWidget {
    protected final static Color translucent = new Color( 0, 0, 0, 0 );
    private WidgetPanel panel = null;

    public PreviewWidget() {
        super();
        setLayout( null );
//          setBorder( BorderFactory.createEtchedBorder() );        
    }

    public PreviewWidget( WidgetModel model ) {
        super( model );
    }

    public Color getPreferredColor() {
        return translucent;
    }

    abstract protected String getSelector();

    protected void setup() {
        synchronized( this ) {
            Document doc = getDocument();
            if ( doc!=null ) {
                panel = new PreviewWidgetPanel( doc, getSelector() );
                panel.setOpaque( false );
                panel.setDesignMode( true );
                add( panel, BorderLayout.CENTER );
            }
        }
    }

    protected void update( Observable o ) {
        if ( panel==null ) {
            setup();
            repaint();
        }
        super.update( o );
    }

    public void setBounds( int x, int y, int w, int h ) {
        if ( panel!=null && (w!=getWidth() || h!=getHeight()) )
            scalePreviewTo( panel );
        super.setBounds( x, y, w, h );
        if ( panel!=null )
            panel.setBounds( 0, 0, w, h );
    }

    public void setSize( int w, int h ) {
        if ( panel!=null && (w!=getWidth() || h!=getHeight()) )
            scalePreviewTo( panel );
        super.setSize( w, h );
        if ( panel!=null )
            panel.setSize( w, h );
    }

    protected void scalePreviewTo( JComponent comp ) {
        Insets i = comp.getInsets();
        panel.scaleTo( new Dimension( (comp.getWidth()-i.left-i.right-1),
                                      (comp.getHeight()-i.top-i.bottom-1) ) );
    }

    public ContextMenu getContextMenu() {
        ContextMenu m = super.getContextMenu();
//          m.addSeparator();
//          JCheckBoxMenuItem cb = new JCheckBoxMenuItem( new OpaqueAction() );
//          m.add( cb );
        return m;
    }

    protected class OpaqueAction extends AbstractAction {
        public OpaqueAction() {
            putValue( Action.NAME, LT( "Undurchsichtig" ) );
        }

        public void actionPerformed( ActionEvent e ) {
            JCheckBoxMenuItem cb = (JCheckBoxMenuItem)e.getSource();
            boolean state = cb.getState();
            PreviewWidget.this.setOpaque( state );
            System.out.println( "actionPerformed: "+state );
        }
    }

    protected static class PreviewWidgetPanel extends WidgetPanel {
        public PreviewWidgetPanel( Document doc, String id ) {
            super( doc, id );
        }

        protected boolean rejectWidget( Widget w ) {
            return w instanceof PreviewWidget;
        }
    }
}

