package de.uniwuerzburg.physik.pakma.gui.widget;

import java.util.*;
import java.awt.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


/**
 * TransformWidgetBase
 *
 * TransformWidgetBase ist die Basisklasse aller transformierbaren
 * Widgets. Sie erlaubt affine Transformationen.
 *
 * Kernst�ck ist ein <code>GeneralPath</code> dessen Punkte im model
 * gespeichert werden. Ausserdem wird das Drehzentrum im model
 * gespeichert. Alle Punkte werden in Absolutkoordinaten angegeben.
 *
 * <code>GeneralPath</code> erm�glicht beliebige "Polygone" mit geraden,
 * einfach und zweifach gekr�mmten Linien (Bezier) .
 *
 * Eckpunkte im model: p00 bis p03
 *
 *
 * @version $Revision: 1.21 $
 * @author: M. Suleder 05.04.2001
 **/

public abstract class TransformWidgetBase extends AnimWidgetBase {
    public final static String CENTER_OF_ROTATION = "RotatePoint";
    public final static String NUMBER_OF_POINTS = "pointsCount";
    public final static String ATTR_SHEAR_ANGLE = "shearangle";
    public final static String ATTR_ISCLOSED = "isclosed";
    protected GeneralPath path = new GeneralPath();
    protected Shape shape;
    protected final static int LINE_WIDTH = 2;
    private BasicStroke stroke = new BasicStroke( LINE_WIDTH,
                                                  BasicStroke.CAP_ROUND,
                                                  BasicStroke.JOIN_BEVEL );
         
    public TransformWidgetBase( WidgetModel model ) {
        super( model );
    }
	
    public TransformWidgetBase( WidgetModel model, int x, int y,
                                int w, int h ) {
    	super( model, x, y, w, h );
    }

    public TransformWidgetBase() {
        super();
    }

    public WidgetModifier getResizeModifier() {
        return new ResizePolygonModifier( this );
    }

    public WidgetModifier getRotateModifier() {
        return new RotatePolygonModifier( this );
    }
    
    public WidgetModifier getShearModifier() {
        return new ShearBorderModifier( this );
    }

    public ControlStrategy getControl() {
        return super.getControl();
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if ( pd == null )
            pd = new PropertyDialog(model);
        PropertyDialogSheet ort = new OrtSheet( pd, LT( "Location" ) );
        pd.addSheet( getWinkelDialogSheet( pd ), PropertyDialog.FRONT );
        pd.addSheet( ort, PropertyDialog.FRONT );

        return pd;
    }

    public PropertyDialogSheet getWinkelDialogSheet( PropertyDialog pd ) {
        return new WinkelSheet( pd, LT( "Angle" ) );
    }

    public Dimension getPreferredSize( int size ) {
    	return new Dimension(1, 1);
    }

    public ContextMenu getContextMenu() {
        ContextMenu m = super.getContextMenu();
        m.add( LT( "Rotate") , new RotateWidgetAction() );
        return m;
    }
    
    /**
     * Ist true innerhalb des Pfades und in einem
     * Abstand von SENSIBLE_AREA/2 um die Randlinien.
     */
    public boolean contains( int x, int y ) {
    	final int SENSIBLE_AREA = 25;
        if ( isLocked() )
            return false;
        Shape shape = ( new BasicStroke( SENSIBLE_AREA, BasicStroke.CAP_BUTT,
                                         BasicStroke.JOIN_MITER ) ).createStrokedShape( path );
        Point2D pt = new Point2D.Double( x + getX(), y + getY() );
        return shape.contains( pt ) || path.contains( pt );
    }

    public void paint( Graphics g ) {
    	Graphics2D g2d = (Graphics2D) g;
    	if ( isAntiAliased ) {
            g2d.setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                  RenderingHints.VALUE_ANTIALIAS_ON);
        }
        AffineTransform preserved = g2d.getTransform();
    	//*Bounds zeichnen:
    	//g.setColor( Color.lightGray );
    	//g.fillRect(  0, 0, getWidth(), getHeight() );
        //*Shape zeichnen: 
        g.setColor( color );	
    	if ( shape == null )
            shape = stroke.createStrokedShape( path );
    	Rectangle bounds = shape.getBounds();
    	g2d.transform( AffineTransform.getTranslateInstance( -bounds.getX(), -bounds.getY() ) );
        g2d.fill( shape );
    	g2d.setTransform( preserved );
        super.paint( g );
    }
    
    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        wm.setInt( ATTR_ISCLOSED, 0 );
    }
    
    protected void update( Observable o ) {
    	super.update( o );
        path = getPath();
    	shape = stroke.createStrokedShape( path );
    	setBounds( shape.getBounds() );
    }

    /**
     * Gibt den aktuellen Path aus dem model zur�ck
     *
     * @return GeneralPath
     **/
    public GeneralPath getPath() {
    	return getPathFromModel( model );
    }   
    
    public GeneralPath getPathFromModel( WidgetModel wm ) {
    	GeneralPath path = new GeneralPath();
    	path.setWindingRule( getWindingRule() );
    	if ( wm.contains( NUMBER_OF_POINTS ) ) {
            int n = wm.getInt( NUMBER_OF_POINTS );
            if (n>0) {
                path.reset();
                Point2D pt = wm.getPoint( "p00" );
                path.moveTo( (float) pt.getX(), (float) pt.getY() );
                for (int i=1; i<n; i++) {
                    pt = wm.getPoint( "p0"+i );
                    path.lineTo( (float) pt.getX(), (float) pt.getY() );
                }
                boolean isclosed = ( wm.getInt( ATTR_ISCLOSED ) == 1 );
                if ( isclosed )
                    path.closePath();
            }
        }
    	return path;
    }

    /**
     * Gibt das Rotationszentrum aus dem model zurueck
     **/
    public Point2D getRotatePoint() {
    	return model.getPoint( CENTER_OF_ROTATION );
    }

    public void setWindingRule( int rule ){
    	path.setWindingRule(rule);
    }

    public int getWindingRule(){
    	return path.getWindingRule();
    }   

    /**
    * Berechnet f�r ein gedrehtes Rechteck das umgebende
    * Boundingrechteck aus den Seitenl�ngen des Rechtecks
    */
    public static Point2D boundsToSystem( Point2D userBounds, double phi ) {
    	double w = userBounds.getX();
    	double h = userBounds.getY();
    	System.out.println( "phi="+phi );
    	System.out.println( "User: w="+w+" h="+h );
    	phi = ( phi + 2 * Math.PI ) % Math.PI;
    	if ( phi > Math.PI/2 )
            phi = Math.PI - phi;
    	return new Point2D.Double( w * Math.cos( phi ) + h * Math.sin( phi ),
    	                           w * Math.sin( phi ) + h * Math.cos( phi ) );
    }

    /**
    * Berechnet f�r ein gedrehtes Rechteck die Seitenl�ngen
    * des Rechtecks aus dem umgebenden Boundingrechteck
    */
    public static Point2D boundsToUser( Point2D systemBounds, double phi ) {
    	double w = systemBounds.getX();
    	double h = systemBounds.getY();
    	System.out.println( "phi="+phi );
    	System.out.println( "System: w="+w+" h="+h );
    	phi = ( phi + 2 * Math.PI ) % Math.PI;
    	if ( phi > Math.PI/2 )
            phi = Math.PI - phi;
    	double n = 1 - 2 * Math.cos( phi ) * Math.cos( phi );
    	if ( n==0.0 )
            return new Point2D.Double( w, h );
        return new Point2D.Double( ( h * Math.sin( phi ) - w * Math.cos( phi ) ) / n,
                                   ( w * Math.sin( phi ) - h * Math.cos( phi ) ) / n );
    }

    public Point2D getCenterFromModel( WidgetModel wm ) {
        int x = wm.getInt( WidgetModel.ATTR_X );
        int y = wm.getInt( WidgetModel.ATTR_Y );
        int w = wm.getInt( WidgetModel.ATTR_WIDTH );
        int h = wm.getInt( WidgetModel.ATTR_HEIGHT );
        return new Point2D.Double( x + w / 2, y + h / 2 );
    }

    public Point2D getExactCenterFromModel( WidgetModel wm ) {
        Rectangle2D rect = getExactBoundsFromModel( wm );
        return new Point2D.Double( rect.getCenterX(), rect.getCenterY() );
    }

    public Point2D getBoundsFromModel( WidgetModel wm ) {
        int w = wm.getInt( WidgetModel.ATTR_WIDTH );
        int h = wm.getInt( WidgetModel.ATTR_HEIGHT );
        return new Point2D.Double( w, h );
    }

    public Rectangle2D getExactBoundsFromModel( WidgetModel wm ) {
        GeneralPath gp = getPathFromModel( wm );
        return gp.getBounds2D();
    }

    /**
    * Generiert die PASCL-Befehle <code>moveTo()</code>,
    * <code>resize()</code>, <code>rotate()</code>
    * und <code>shear()</code>
    * (in dieser Reihenfolge)
    */
    protected String getBoundsScript(WidgetModel wm) {
    	if ( wm == null )
            return null;
    	String sx = wm.getString( OrtSheet.ATTR_TERM_X );
    	String sy = wm.getString( OrtSheet.ATTR_TERM_Y );
    	String sw = wm.getString( OrtSheet.ATTR_TERM_WIDTH );
    	String sh = wm.getString( OrtSheet.ATTR_TERM_HEIGHT );
    	String sa = wm.getString( OrtSheet.ATTR_TERM_ANGLE );
    	String ss = wm.getString( OrtSheet.ATTR_TERM_SHEAR_ANGLE );
    	boolean bx = ( sx==null ) || ( sx.equals("") );
    	boolean by = ( sy==null ) || ( sy.equals("") );
    	boolean bw = ( sw==null ) || ( sw.equals("") );
    	boolean bh = ( sh==null ) || ( sh.equals("") );
    	boolean ba = ( sa==null ) || ( sa.equals("") );
    	boolean bs = ( ss==null ) || ( ss.equals("") );
    	if ( bx && by && bw && bh && ba && bs )
            return null;
    	Point2D c = getCenterFromModel( wm );
        Point2D b = getBoundsFromModel( wm );
        //---
        CoordinateTransform ct = new CoordinateTransform( wm );
        c = ct.transformFromScreen( c );
        b = ct.deltaTransformFromScreen( b );
        //---
    	String name = "<"+wm.getName()+">.";
    	String s1 = null;
    	String s2 = null;
    	String s3 = null;
    	String s4 = null;
    	if ( !bx || !by ) {
            if ( bx )
                sx = String.valueOf( (int) c.getX() );
            if ( by )
                sy = String.valueOf( (int) c.getY() );
            s1 = new String( name + "moveCenterTo("+sx+", "+sy+");" );
        }
    	if ( !bw || !bh ) {
            if ( bw )
                sw = String.valueOf( b.getX() );
            if ( bh )
                sh = String.valueOf( b.getY() );
            s2 = new String( name + "resize("+sw+", "+sh+");" );
        }
        if ( !ba ) {
            s3 = new String( name + "rotate("+sa+");" );
        }
        if ( !bs ) {
            s4 = new String( name + "shear("+ss+");" );
        }
        String script = new String();
        if ( s1!=null ) {
            if ( !script.equals("") )
                script += "\n";
            script += s1;
        }
    	if ( s2!=null ) {
            if ( !script.equals("") )
                script += "\n";
            script += s2;
        }
    	if ( s3!=null ) {
            if ( !script.equals("") )
                script += "\n";
            script += s3;
        }
        if ( s4!=null ) {
            if ( !script.equals("") )
                script += "\n";
            script += s4;
        }
        return script;
    }
}
