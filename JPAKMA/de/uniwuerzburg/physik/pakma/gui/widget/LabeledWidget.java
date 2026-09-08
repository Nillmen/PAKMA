package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Font;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.geom.Rectangle2D;
import java.util.Observable;

import javax.swing.JLabel;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

/**
 * LabeledWidget ist ein Widget mit optionalen textuellen Labels an
 * allen vier Seiten des Widgets.
 *
 * @version $Revision: 1.17 $
 * @see Widget
 **/
public class LabeledWidget extends Widget {
    public final static int TOP = 0;
    public final static int BOTTOM = 1;
    public final static int LEFT = 2;
    public final static int RIGHT = 3;
    public final static String ATTR_TOP_LABEL = "toplabel";
    public final static String ATTR_BOTTOM_LABEL = "bottomlabel";
    public final static String ATTR_LEFT_LABEL = "leftlabel";
    public final static String ATTR_RIGHT_LABEL = "rightlabel";

    private final static String[] labelAttr = { ATTR_TOP_LABEL,
                                                ATTR_BOTTOM_LABEL,
                                                ATTR_LEFT_LABEL,
                                                ATTR_RIGHT_LABEL };
    private Label[] label = new Label[4];

    public LabeledWidget() {
        super();
    }

    public LabeledWidget( WidgetModel model ) {
        super( model );
    }

    protected Label createLabel( String text, int position ) {
        Label label = new Label( this, position );
        getPanel().add( label );
        return label;
    }

    public void setLabelText( String text, int position ) {
        if ( getPanel()!=null ) {
            if ( label[position]==null )
                label[position] = createLabel( text, position );
            label[position].setText( text );
        }
    }

    public String getLabelText( int position ) {
        return (label[position]!=null)?label[position].getText():null;
    }

    public void paintComponent( Graphics g ) {
        paintBackground( g );
        super.paintComponent( g );
        paintBorder( g );
    }

    protected void paintBorder( Graphics g ) {
        if ( border>0 ) {
            g.setColor( Color.black );
            g.drawRect( 0, 0, getWidth()-1, getHeight()-1 );
        }
    }

    public void setBounds( int x, int y, int w, int h ) {
        super.setBounds( x, y, w, h );
        for ( int i=0; i<label.length; i++ )
            if ( label[i]!=null )
                label[i].moveTo( i );
    }

    public void moveToFront() {
        super.moveToFront();
        if ( getPanel()!=null ) {
            for ( int i=0; i<label.length; i++ )
                if ( label[i]!=null )
                    getPanel().moveToFront( label[i] );
        }
    }

    public void moveToBack() {
        super.moveToBack();
        if ( getPanel()!=null ) {
            for ( int i=0; i<label.length; i++ )
                if ( label[i]!=null )
                    getPanel().moveToBack( label[i] );
        }
    }

    public void remove() {
        if ( getPanel()!=null ) {
            getPanel().removeWidget( this );
            for ( int i=0; i<label.length; i++ )
                if ( label[i]!=null )
                    getPanel().remove( label[i] );
        }
    }

    public void setVisible( boolean visible ) {
        super.setVisible( visible );
        for ( int i=0; i<label.length; i++ )
            if ( label[i]!=null )
                label[i].setVisible( visible );
    }

    protected boolean labelTextChanged( int position, String text ) {
        String s = getLabelText( position );
        if ( s==null )
            return true;
        else
            return !s.equals( text );
    }

    protected void update( Observable o ) {
        super.update( o );
        String s = provideLabelText( TOP );
        if ( labelTextChanged( TOP, s ) )
            setLabelText( s, TOP );
        s = provideLabelText( BOTTOM );
        if ( labelTextChanged( BOTTOM, s ) )
            setLabelText( s, BOTTOM );
        s = provideLabelText( LEFT );
        if ( labelTextChanged( LEFT, s ) )
            setLabelText( s, LEFT );
        s = provideLabelText( RIGHT );
        if ( labelTextChanged( RIGHT, s ) )
            setLabelText( s, RIGHT );
    }

    protected String provideLabelText( int position ) {
        if ( position>=0 && position<labelAttr.length )
            return model.getString( labelAttr[position] );
        else
            return null;
    }

    protected Color getLabelColor( int position ) {
        return Color.black;
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if( pd == null )
            pd = new PropertyDialog( model );
        pd.addSheet( new OrtSheet( pd, LT( "Location" ) ), PropertyDialog.FRONT );
        return pd;
    }
    
    public ContextMenu getContextMenu() {
        ContextMenu m =  super.getContextMenu();
        ContextSubmenu sm = getLabelSubMenu( m );
        if ( sm!=null )
            m.add( sm );
        return m;
    }

    protected ContextSubmenu getLabelSubMenu( ContextMenu m ) {
        ContextSubmenu sm = new ContextSubmenu( m, LT( "Labels..." ) );
        sm.add( LT( "Top label" ), new EditWidgetLabelAction( TOP ) );
        sm.add( LT( "Bottom label" ), new EditWidgetLabelAction( BOTTOM ) );
        sm.add( LT( "Left label" ), new EditWidgetLabelAction( LEFT ) );
        sm.add( LT( "Right label" ), new EditWidgetLabelAction( RIGHT ) );
        return sm;
    }
}

/**
 * Spezielle Label-Klasse, die an ein eine der vier Seiten eines
 * LabeledWidgets andockbar ist
 *
 * @see LabeledWidget
 **/
class Label extends JLabel {
    private boolean resize;
    private int position;
    private LabeledWidget parent;

    /**
     * Konstruktor
     *
     * @param parent ist das Widget, an das angedockt wird
     * @param position bezeichnet eine der vier m�glichen Seiten des
     *        Widgets, an das angedockt wird. Die Konstanten hierf�r
     *        sind in LabeledWidget definiert
     **/
    public Label( LabeledWidget parent, int position ) {
        this.position = position;
        this.parent = parent;
    }

    /**
     * Mit dieser Methode kann der Text des Labels ge�ndert werden
     *
     * @param text ist der <code>String</code>-Wert
     **/
    public void setText( String text ) {
        // kleiner Trick: wenn die Gr��e (0,0) bleibt, wird nie
        // paintComponent aufgerufen und wir h�tten nie die
        // Gelegenheit die Gr��e richtig zu berechnen, daher
        // wird die Gr��e hier einfach auf einen beliebigen Wert
        // gesetzt
        setSize( 1, 1 );
        resize = true;
        super.setText( text );
        repaint();
    }

    protected void paintComponent( Graphics g ) {
        if ( resize ) {
            resize = false;
            Graphics2D g2 = (Graphics2D)g;
            Font f = g2.getFont();
            Rectangle2D rect = f.getStringBounds( getText(),
                                                  g2.getFontRenderContext() );
            setSize( new Dimension( (int)rect.getWidth(),
                                    (int)rect.getHeight() ) );
            moveTo( position );
            repaint();
        } else {
            setForeground( parent.getLabelColor( position ) );
            super.paintComponent( g );
        }
    }

    /**
     * Damit die relative Position des Labels an die des
     * Eltern-Widgets angepa�t wird, wird von diesem bei jeder
     * Positionsver�nderung die moveTo()-Methode aufgerufen.
     *
     * @param position ist einer der vier m�glichen Positionen bezogen
     *        auf das Eltern-Widget
     **/
    public void moveTo( int position ) {
        this.position = position;
        switch ( position ) {
        case LabeledWidget.TOP:
            setLocation( parent.getX()+(parent.getWidth()-getWidth())/2,
                         parent.getY()-getHeight()-1 );
            break;
        case LabeledWidget.BOTTOM:
            setLocation( parent.getX()+(parent.getWidth()-getWidth())/2,
                         parent.getY()+parent.getHeight()+1 );
            break;
        case LabeledWidget.LEFT:
            setLocation( parent.getX()-getWidth()-1,
                         parent.getY()+(parent.getHeight()-getHeight())/2 );
            break;
        case LabeledWidget.RIGHT:
            setLocation( parent.getX()+parent.getWidth()+1,
                         parent.getY()+(parent.getHeight()-getHeight())/2 );
            break;
        }
    }
}
