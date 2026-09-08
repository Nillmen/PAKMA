package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.Rectangle;
import java.awt.RenderingHints;
import java.awt.Shape;
import java.awt.geom.*;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


/**
 *
 * ArrowWidget
 * Breitpfeil und gleichzeitig Basisklasse f�r alle Pfeile, Federn etc.
 * durch �berschreiben von updatePath()
 *
 * Wird nicht von TransformWidgetBase abgeleitet, weil es zwar einen
 * Path, aber keine Transformationen ben�tigt.
 *
 * Aus folgenden Gr�nden werden keine Transformationen benutzt: Im
 * Gegensatz zu TransformWidgetBase, wo die Transformationen (in der
 * Reihenfolge Ihrer Ausf�hrung durch den Benutzer) gekoppelt werden,
 * m��te bei Pfeil / Feder immer zuerst gestreckt und dann gedreht
 * werden, damit sie ihre Form beh�lt.  Das w�re soweit kein Problem,
 * jedoch sollen Teile von Pfeil / Feder nicht gestreckt werden,
 * n�mlich z.B. das gerade St�ck am Anfang und am Ende bei der Feder
 * (SPRING_OFFSET) oder die Pfeilspitze bei Pfeilen. Daher wird die
 * Federdehnung in updatePath() "von Hand" berechnet.
 *
 * Breite und Segmentanzahl (Feder) k�nnen mit ArrowParamsCommand
 * ins model geschrieben werden.
 *
 * Terminalpunkte f�r Pin: p1 und p2 (Anfangs und Endpunkt des Pfeils).
 *
 *
 * @version $Revision: 1.32 $
 **/

public class ArrowWidget extends AnimWidgetBase {
    public final static String NAME_OF_STARTPOINT = "from";
    public final static String NAME_OF_ENDPOINT = "to";
    public final static String ATTR_BREADTH = "breadth";
    public final static String ATTR_ISPOLARUSED = "ispolarused";
    public final static String ATTR_DESIGN_HEAD = "headdesign";
    public final static int DESIGN_HEAD_DEFAULT  = 0;
    public final static int DESIGN_HEAD_HAT = 1;
    protected int head = DESIGN_HEAD_DEFAULT;
    protected Color bordercolor = Color.black;
    protected final static int DEF_BREADTH = 50;
    protected double breadth = DEF_BREADTH;
    protected boolean isAntiAliased = true;
    protected GeneralPath path = new GeneralPath();
    protected Point2D preserved_p1 = new Point2D.Double();
    protected Point2D preserved_p2 = new Point2D.Double();
    
    public ArrowWidget( WidgetModel model ) {
        super( model );
    }
	
    public ArrowWidget() {
        super();
    }

    public WidgetModifier getMoveModifier() {
        return new ArrowWidgetModifier( this );
    }

    public WidgetModifier getResizeModifier() {
        return new ArrowWidgetModifier( this );
    }

    public WidgetModifier getRotateModifier() {
        return new ArrowWidgetModifier( this );
    }
    
    public ControlStrategy getControl() {
        return super.getControl();
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if (pd == null)
            pd = new PropertyDialog(model);
        PropertyDialogSheet f = getFusspunktSheet(pd);
        PropertyDialogSheet e = new EndpunktSheet(pd, LT("Vector tip"));
        pd.addSheet(e, PropertyDialog.FRONT);
        pd.addSheet(f, PropertyDialog.FRONT);
        return pd;
    }

    public PropertyDialogSheet getFusspunktSheet( PropertyDialog pd ) {
        return new ArrowSheet( pd, LT( "Vector tail" ) );
    }
		
    public Dimension getPreferredSize( int size ) {
    	return new Dimension(DEF_BREADTH, 2 * DEF_BREADTH);
    }

    public void setBounds( int x, int y, int w, int h ) {
    	super.setBounds( x, y, w, h );
    }
    
    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
    	Color color = getPreferredColor();
        wm.setColor( WidgetModel.ATTR_COLOR, color==null?Color.blue:color );
    	if ( pos==null )
            pos = new Point( 0, 0 );
    	if ( size==null )
            size = getPreferredSize( 0 );
        Point2D from = new Point2D.Double( pos.getX() + size.getWidth()/2,
                                           pos.getY() + size.getHeight() );
    	Point2D to = new Point2D.Double( pos.getX() + size.getWidth()/2, pos.getY() );
        wm.setInt( WidgetModel.ATTR_ZORDER, 0 );
    	wm.setPoint( NAME_OF_STARTPOINT, from );
    	wm.setPoint( NAME_OF_ENDPOINT, to );
    	wm.setDouble( ATTR_BREADTH, size.getWidth() );
    	wm.setInt( ATTR_ISPOLARUSED, 0 );
    }
    
    protected void update( Observable o ) {
    	super.update( o );
    	Point2D p1 = getFrom();
    	Point2D p2 = getTo();
    	checkDistance( p1, p2 );
    	breadth = getBreadth();
    	color = model.getColor( WidgetModel.ATTR_COLOR );
        bordercolor = model.getColor( WidgetModel.ATTR_BORDER_COLOR, Color.black );
    	setBounds( updatePath( p1, p2 ) );
        head = model.getInt( ATTR_DESIGN_HEAD, DESIGN_HEAD_DEFAULT );
    }

    protected void updateBounds( Observable o ) {
        // bounds wird schon innerhalb update() gesetzt...
    }
    
    /**
     * Versucht f�r den Fall dass die Punkte from und to aufeinander liegen,
     * diese so anzupassen, dass der Pfad m�glichst vern�nftig gezeichnet wird,
     * n�mlich in Richtung der zuletzt g�ltigen Punkte.
     **/
    protected void checkDistance( Point2D p1, Point2D p2 ) {
    	final int MINIMUM_DISTANCE = 3;
    	final int PRESERVE_DISTANCE = 15;
    	double d = p1.distance( p2 );
        if ( d > PRESERVE_DISTANCE ) {
            preserved_p1.setLocation( p1 );
            preserved_p2.setLocation( p2 );
        }
        if ( d > MINIMUM_DISTANCE )
            return;
    	double dx = preserved_p2.getX() - preserved_p1.getX();
    	double dy = preserved_p2.getY() - preserved_p1.getY();
    	double b = Math.sqrt( dx*dx + dy*dy );
    	dx = MINIMUM_DISTANCE * dx / b;
    	dy = MINIMUM_DISTANCE * dy / b;
    	if ( p2.equals( preserved_p2 ) )
            p1.setLocation( p2.getX() - dx, p2.getY() - dy );
    	else
            p2.setLocation( p1.getX() + dx, p1.getY() + dy );
    }
    
    /**
     * Ist true innerhalb des Pfades und in einem
     * Abstand von SENSIBLE_AREA/2 um die Randlinien.
     **/
    public boolean contains( int x, int y ) {
        final int SENSIBLE_AREA = 25;
        if ( isLocked() )
            return false;
        Shape shape = (new BasicStroke( SENSIBLE_AREA, BasicStroke.CAP_BUTT,
                                         BasicStroke.JOIN_MITER )).createStrokedShape( path );
        Point2D pt = new Point2D.Double( x + getX(), y + getY() );
        return shape.contains( pt ) || path.contains( pt );
    }

    public void paint( Graphics g ) {
        g.setColor( color );
        Graphics2D g2d = (Graphics2D) g;
        if ( isAntiAliased ) {
            g2d.setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                  RenderingHints.VALUE_ANTIALIAS_ON );
        }
        g2d.transform( AffineTransform.getTranslateInstance( -getX(), -getY() ) );
        paintPath( g2d );
    }
    
    /**
     * Spezifische Anweisungen f�r das Zeichnen des Pfades
     **/
    public void paintPath( Graphics2D g2d) {
    	g2d.fill( path );
        if ( border>0 ) {
            g2d.setColor( bordercolor );
            g2d.draw( path );
        }
    }

    protected void paintBackground( Graphics g ) {
    }

    /**
     * Ermittelt aus from, to und breadth den path f�r den Pfeil
     * und gibt das Bounding-Rechteck zur�ck.
     *
     * Diese Methode muss von abgeleiteten Objekten mit anderer Form �berschrieben werden.
     *
     * mx,my - Vektor in Richtung der Feder (L�nge 1)
     * b  - L�nge unnormierter Federvektor
     * nx,ny - Normalenvektor der Feder (L�nge breadth/2)
     **/
    protected Rectangle updatePathDefaultDesign( Point2D from, Point2D to ) {
    	final double B_RATIO = 0.5;  // Breitenverh�ltnis Schaft/Pfeilspitze
    	double x2 = from.getX();
    	double y2 = from.getY();
    	double x1 = to.getX();
    	double y1 = to.getY();
    	double mx = ( x2 - x1 );
    	double my = ( y2 - y1 );
    	double b = ( Math.sqrt( (mx) * (mx) + (my) * (my) ) );
    	mx = mx / b;
    	my = my / b;
    	double nx =  my * breadth / 2;
    	double ny = -mx * breadth / 2;
        // die folgende Bestimmung der Pfeilspitzenl�nge kapiere ich auch nicht
        // daher fuer's Erste auskommentiert und ersetzt
        /*
         double l = 2 * breadth / 3;	//L�nge der Pfeilspitze
         if ( 2*l>=b ) {
             l = b/2;
             b = b/2;
         } else
         b = b - l;		//L�nge Pfeilschaft
         */
        //--------------------------------------------
        // gleiches wie in BarWidget, ich verstehe den tieferen Sinn
        // nicht und habe die folgenden auskommentierten Anweisungen
        // daher durch den Block dahinter ersetzt
        /*
         path.moveTo( (float) x2, (float) y2 );
         path.lineTo( (float) (x2 - mx), (float) (y2 - my) );
         path.moveTo( (float) x1, (float) y1 );
         path.lineTo( (float) (x1 + mx), (float) (y1 + my) );
         path.moveTo( (float) (x1 + mx), (float) (y1 + my) );
         path.lineTo( (float) (x1 + l*mx - nx), (float) (y1 + l*my - ny) );
         path.lineTo( (float) (x1 + l*mx - nx*B_RATIO),
                      (float) (y1 + l*my - ny*B_RATIO) );
         path.lineTo( (float) (x2 - mx - nx*B_RATIO),
                      (float) (y2 - my - ny*B_RATIO) );
         path.lineTo( (float) (x2 - mx + nx*B_RATIO),
                      (float) (y2 - my + ny*B_RATIO) );
         path.lineTo( (float) (x1 + l*mx + nx*B_RATIO),
                      (float) (y1 + l*my + ny*B_RATIO) );
         path.lineTo( (float) (x1 + l*mx + nx),
                      (float) (y1 + l*my + ny) );
         path.closePath();
         */
        // die Bezeichnungen gehen hier ja leider total durcheinander.
        // Die L�nge der Hypothenuse ist b, l ist nicht die L�nge des
        // Vektors, sondern der Pfeilspitze. mx/my ist der Einheitsvektor
        // in Pfeilrichtung, nx/ny die auf die Breite skalierte Normale.
        // Der Punkt x3/y3 kennzeichnet den �bergang von Schaft auf Spitze,
        // auf der Linie von x1/y1 nach x2/y2 liegend.
        // Achso ja, vergessen zu erw�hnen: die Pfeilspitze ist x1/y1 und
        // nicht x2/y2! Etwas verwirrend :-)
        double l = breadth;
        if ( l>b )
            l = b;
        double x3 = x1 + mx*l;
        double y3 = y1 + my*l;
        path.moveTo( (float)(x2+nx), (float)(y2+ny) );
        path.lineTo( (float)(x3+nx), (float)(y3+ny) );
        path.lineTo( (float)(x3+nx/B_RATIO), (float)(y3+ny/B_RATIO) );
        path.lineTo( (float)(x1), (float)(y1) );
        path.lineTo( (float)(x3-nx/B_RATIO), (float)(y3-ny/B_RATIO) );
        path.lineTo( (float)(x3-nx), (float)(y3-ny) );
        path.lineTo( (float)(x2-nx), (float)(y2-ny) );
        path.closePath();
    	//--------------------------------------------
    	return path.getBounds();
    }

    // Dieser Pfeil sieht aus und verh�lt sich so wie der Breitpfeil in
    // 'good old' PAKMA.
    protected Rectangle updatePathHatDesign( Point2D from, Point2D to ) {
    	final double HAT_SCALE = 1.2;  // Breite der Pfeilspitze
        final double HAT_LENGTH = 14;  // feste H�he der Pfeilspitze
    	double x2 = from.getX();
    	double y2 = from.getY();
    	double x1 = to.getX();
    	double y1 = to.getY();
    	double mx = x2 - x1;
    	double my = y2 - y1;
    	double length = Math.sqrt( mx*mx + my*my );
    	mx = mx / length;
    	my = my / length;
    	double nx =  my * breadth / 2;
    	double ny = -mx * breadth / 2;
        
        // Wie in updatePathDefaultDesign() gehen die Bezeichnungen
        // historisch gewachsen durcheinander ;-)
        double hatLength = HAT_LENGTH;
        if ( hatLength>length )
            hatLength = length;
        double x3 = x1 + mx*hatLength;
        double y3 = y1 + my*hatLength;
        path.moveTo( (float)(x2+nx), (float)(y2+ny) );
        path.lineTo( (float)(x3+nx), (float)(y3+ny) );
        path.lineTo( (float)(x3+nx*HAT_SCALE), (float)(y3+ny*HAT_SCALE) );
        path.lineTo( (float)(x1), (float)(y1) );
        path.lineTo( (float)(x3-nx*HAT_SCALE), (float)(y3-ny*HAT_SCALE) );
        path.lineTo( (float)(x3-nx), (float)(y3-ny) );
        path.lineTo( (float)(x2-nx), (float)(y2-ny) );
        path.closePath();

    	return path.getBounds();
    }
    
    public Rectangle updatePath( Point2D from, Point2D to ) {
    	path.reset();
        switch ( head ) {
            case DESIGN_HEAD_HAT:
                return updatePathHatDesign( from, to );
            case DESIGN_HEAD_DEFAULT:
            default:
                return updatePathDefaultDesign( from, to );
        }
    }
	
    public Point2D getFrom() {
        return model.getPoint( NAME_OF_STARTPOINT );
    }
    
    public Point2D getTo() {
    	return model.getPoint( NAME_OF_ENDPOINT );
    }
    
    public double getBreadth() {
        return model.getDouble( ATTR_BREADTH, DEF_BREADTH );
    }
    
    public void paintTerminals( Graphics g ){
    	if ( !isDesignMode() )
            return;
    	Point2D p1 = getFrom();
    	Point2D p2 = getTo();
    	int d = TERMINAL_VISIBLE_RADIUS;
    	super.paintTerminals( g );
    	Graphics2D g2d = (Graphics2D)g;
        if ( isAntiAliased ) {
            g2d.setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                  RenderingHints.VALUE_ANTIALIAS_ON );
        }
        g2d.fillOval( (int)p1.getX()-d, (int)p1.getY()-d, 2*d, 2*d );
        g2d.fillOval( (int)p2.getX()-d, (int)p2.getY()-d, 2*d, 2*d );
    }
    
    public String getTerminalName( int x, int y ){
    	Point2D p1 = getFrom();
    	Point2D p2 = getTo();
    	int d = TERMINAL_INVISIBLE_RADIUS;
        Rectangle rect = new Rectangle( x-d, y-d, 2*d, 2*d );
    	if ( rect.contains( p1 ) )
            return new String( NAME_OF_STARTPOINT );
    	if ( rect.contains( p2 ) )
            return new String( NAME_OF_ENDPOINT );
    	return null;
    }
    
    public Point getCenterPoint() {
    	return null;
    }

    /**
    * Generiert die PASCL-Befehle <code>moveStart()</code>,
    * <code>moveEnd()</code>, <code>moveEndPolar()</code>,
    * <code>moveVector()</code>, <code>moveVectorPolar()</code>.
    *
    * Um eine bessere Kompatibilit�t mit PinWidgets zu erm�glichen
    * werden die Befehle <code>moveVector()</code> und <code>moveVectorPolar()</code>,
    * bei denen beide Punkte des Vektors festgelegt werden, wenn m�glich vermieden.
    *
    * Diese Funktion ist etwas ausgeufert... :-0
    */
    protected String getBoundsScript( WidgetModel wm ) {
    	if ( wm == null )
            return null;
    	boolean isPolarUsed = ( wm.getInt( ATTR_ISPOLARUSED ) == 1 );
    	String sax = wm.getString( FusspunktSheet.ATTR_TERM_X_START );
    	String say = wm.getString( FusspunktSheet.ATTR_TERM_Y_START );
    	String sex;
    	String sey;
        if ( isPolarUsed ) {
            sex = wm.getString( EndpunktSheet.ATTR_TERM_LENGTH );
            sey = wm.getString( EndpunktSheet.ATTR_TERM_ANGLE );
    	} else {
            sex = wm.getString( EndpunktSheet.ATTR_TERM_X_END );
            sey = wm.getString( EndpunktSheet.ATTR_TERM_Y_END );
        }
    	boolean bax = ( sax==null ) || ( sax.equals("") );
    	boolean bay = ( say==null ) || ( say.equals("") );
    	boolean bex = ( sex==null ) || ( sex.equals("") );
    	boolean bey = ( sey==null ) || ( sey.equals("") );
	if ( bax && bay && bex && bey )
            return null;
        Point2D from = wm.getPoint( NAME_OF_STARTPOINT );
        Point2D to = wm.getPoint( NAME_OF_ENDPOINT );
	if ( ( from==null ) || ( to==null ) )
            return null;
	CoordinateTransform ct = new CoordinateTransform( wm );
	from = ct.transformFromScreen( from );
        to = ct.transformFromScreen( to );
        if ( isPolarUsed ) {
            to = CoordinateTransform.cartesianToPolar( to.getX() - from.getX(),
                                                       to.getY() - from.getY() );
        }
        if ( bax )
            sax = String.valueOf( from.getX() );
	if ( bay )
            say = String.valueOf( from.getY() );
	if ( bex )
            sex = String.valueOf( to.getX() );
	if ( bey )
            sey = String.valueOf( to.getY() );
    	String script = new String();
    	script += "<"+wm.getName()+">.";
    	//---Fall 1: from nicht variabel, to variabel---
    	if ( bax && bay && !( bex && bey ) ) {
            if ( isPolarUsed ) {
                script += "moveEndPolar";
                script += "("+sex+","+sey+");";
            } else {
                script += "moveEnd";
                script += "("+sex+","+sey+");";
            }
    	}
    	//---Fall 2: from variabel, to nicht variabel---
        if ( bex && bey && !( bax && bay ) ) {
            if ( isPolarUsed ) {
                script += "moveVectorPolar";
                script += "("+sax+","+say+","+sex+","+sey+");";
            } else {
                script += "moveStart";
                script += "("+sax+","+say+");";
            }
	}
    	//---Fall 3: from variabel, to variabel---
    	if ( !( bax && bay ) && !( bex && bey ) ) {
            if ( isPolarUsed ) {
                script += "moveVectorPolar";
                script += "("+sax+","+say+","+sex+","+sey+");";
            } else {
                script += "moveVector";
                script += "("+sax+","+say+","+sex+","+sey+");";
            }
        }
    	return script;
    }

    // tut einem im Herz weh, aber da es leider kein einheitliches MoveCommand fuer alle Widgets gibt
    // muss diese Methode hier ueberschrieben werden...
    protected Command keyboardMove( int dx, int dy, boolean speedup ) {
        if ( speedup ) {
            dx *= 10;
            dy *= 10;
        }
        Point2D from = getFrom();
        Point2D to = getTo();
        from.setLocation( from.getX()+dx, from.getY()+dy );
        to.setLocation( to.getX()+dx, to.getY()+dy );
        return new ArrowWidgetCommand( getModel(), from, to );
    }    
}
