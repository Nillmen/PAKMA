package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.*;
import java.awt.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;

// durch die Messungen bedingt:
import de.uniwuerzburg.physik.pakma.measle.*;

public class WidgetFunctions extends BuiltInFunctions {
    public WidgetFunctions( PASCLInterpreter interpreter ) {
        super( interpreter );
    }

    protected void setupFunctionTable() {
        super.setupFunctionTable();

        put( new GetAttrFunctionNode() );
        put( new SetAttrFunctionNode() );
        put( new GetXFunctionNode() );
        put( new GetYFunctionNode() );
        put( new GetWidthFunctionNode() );
        put( new GetHeightFunctionNode() );
        put( new MoveToFunctionNode() );
        put( new MoveCenterToFunctionNode() );
        put( new ResizeFunctionNode() );
        put( new RotateFunctionNode() );
        put( new ShearFunctionNode() );
        put( new GetValueFunctionNode() );
        put( new SetValueFunctionNode() );
        put( new MoveVectorHeadFunctionNode() );
        put( new MoveVectorHeadPolarFunctionNode() );
        put( new MoveVectorTailFunctionNode() );
        put( new MoveVectorFunctionNode() );
        put( new MoveVectorPolarFunctionNode() );
        put( new GetColorFunctionNode() );
        put( new SetColorFunctionNode() );
        put( new GetTextFunctionNode() );
        put( new SetTextFunctionNode() );
        put( new GetPointXFunctionNode() );
        put( new GetPointYFunctionNode() );
        put( new GetPointFunctionNode() );
        put( new SetPointFunctionNode() );
        put( new GraphAddPointFunctionNode() );
        put( new GraphClearFunctionNode() );
        put( new IsVisibleFunctionNode() );
        put( new SetVisibleFunctionNode() );
        put( new StampNode() );
        put( new ClearCanvasNode() );
        put( new CreateWidgetNode() );
        put( new SetGroupVisibleFunctionNode() );
        put( new OnChangeFunctionNode() );

        // Messfunktionen
        put( new MeasleSetupMeasurementNode() );
        put( new MeasleTidyupMeasurementNode() );
        put( new MeasleDefineChannelsNode() );
        put( new MeasleStartMeasurementNode() );
        put( new MeasleStopMeasurementNode() );
        put( new MeasleGetMeasurementNode() );
        put( new MeasleGetChannelsNode() );
    }
}

// ----------------------------------------------------------------------

class GetAttrFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        return getAttribute( wm, getArg( 0 ).eval().getStringValue() );
    }

    public String getName() {
        return "getAttr";
    }
}

class SetAttrFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        DataObj value = getArg( 1 ).eval();
        setAttribute( wm,
                      getArg( 0 ).eval().getStringValue(),
                      value );
        return value;
    }

    public String getName() {
        return "setAttr";
    }
}

class GetXFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        return new IntDataObj( wm.getInt( WidgetModel.ATTR_X ) );
    }

    public String getName() {
        return "getX";
    }
}

class GetYFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        return new IntDataObj( wm.getInt( WidgetModel.ATTR_Y ) );
    }

    public String getName() {
        return "getY";
    }
}

class GetWidthFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        return new IntDataObj( wm.getInt( WidgetModel.ATTR_WIDTH ) );
    }

    public String getName() {
        return "getWidth";
    }
}

class GetHeightFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        return new IntDataObj( wm.getInt( WidgetModel.ATTR_HEIGHT ) );
    }

    public String getName() {
        return "getHeight";
    }
}

class MoveToFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        Widget proto = WidgetFactory.getPrototype( wm );
        if ( proto!=null ) {
            Command cmd = proto.getMoveCommand( wm,
                                   getArg( 0 ).eval().getRealValue(),
                                   getArg( 1 ).eval().getRealValue() );
            if ( cmd!=null )
                cmd.execute( null );
        }
        return DataObj.NULL;
    }

    public String getName() {
        return "moveTo";
    }
}

class MoveCenterToFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        Widget proto = WidgetFactory.getPrototype( wm );
        if ( proto!=null ) {
            Command cmd = proto.getMoveCenterCommand( wm,
                                    getArg( 0 ).eval().getRealValue(),
                                    getArg( 1 ).eval().getRealValue() );
            if ( cmd!=null )
                cmd.execute( null );
        }
        return DataObj.NULL;
    }

    public String getName() {
        return "moveCenterTo";
    }
}

class ResizeFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        Widget proto = WidgetFactory.getPrototype( wm );
        if ( proto!=null ) {
            Command cmd = proto.getResizeCommand( wm,
                                   getArg( 0 ).eval().getRealValue(),
                                   getArg( 1 ).eval().getRealValue() );
            if ( cmd!=null )
                cmd.execute( null );
        }
        return DataObj.NULL;
    }

    public String getName() {
        return "resize";
    }
}

class RotateFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        Widget proto = WidgetFactory.getPrototype( wm );
        if ( proto!=null ) {
            Command cmd = proto.getRotateCommand( wm,
                                   getArg( 0 ).eval().getRealValue() );
            if ( cmd!=null )
                cmd.execute( null );
        }
        return DataObj.NULL;
    }

    public String getName() {
        return "rotate";
    }
}

class ShearFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        Widget proto = WidgetFactory.getPrototype( wm );
        if ( proto!=null ) {
            Command cmd = proto.getShearCommand( wm,
                                   getArg( 0 ).eval().getRealValue() );
            if ( cmd!=null )
                cmd.execute( null );
        }
        return DataObj.NULL;
    }

    public String getName() {
        return "shear";
    }
}

class MoveVectorTailFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        (new ArrowWidgetCommand( wm,
                new Point2D.Double( getArg( 0 ).eval().getRealValue(),
                                    getArg( 1 ).eval().getRealValue() ),
                null
            )).execute( null );
        return DataObj.NULL;
    }

    public String getName() {
        return "moveStart";
    }
}

class MoveVectorHeadFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        (new ArrowWidgetCommand( wm,
                null,
                new Point2D.Double( getArg( 0 ).eval().getRealValue(),
                                    getArg( 1 ).eval().getRealValue() )
            )).execute( null );
        return DataObj.NULL;
    }

    public String getName() {
        return "moveEnd";
    }
}

class MoveVectorHeadPolarFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        //Point2D tail = wm.getPoint( ArrowWidget.NAME_OF_STARTPOINT );
        double r = getArg( 0 ).eval().getRealValue();
        double phi = getArg( 1 ).eval().getRealValue();
        (new ArrowWidgetCommand( wm,
                null,
                new Point2D.Double( r, phi ),
                true
            )).execute( null );
        return DataObj.NULL;
    }

    public String getName() {
        return "moveEndPolar";
    }
}

class MoveVectorFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        (new ArrowWidgetCommand( wm,
                new Point2D.Double( getArg( 0 ).eval().getRealValue(),
                                    getArg( 1 ).eval().getRealValue() ),
                new Point2D.Double( getArg( 2 ).eval().getRealValue(),
                                    getArg( 3 ).eval().getRealValue() )
            )).execute( null );
        return DataObj.NULL;
    }

    public String getName() {
        return "moveVector";
    }
}

class MoveVectorPolarFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        double x = getArg( 0 ).eval().getRealValue();
        double y = getArg( 1 ).eval().getRealValue();
        double r = getArg( 2 ).eval().getRealValue();
        double phi = getArg( 3 ).eval().getRealValue();
        (new ArrowWidgetCommand( wm,
                new Point2D.Double( x, y ),
                new Point2D.Double( r, phi ),
                true
            )).execute( null );
        return DataObj.NULL;
    }

    public String getName() {
        return "moveVectorPolar";
    }
}

class GetValueFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        if ( getArgCount()>0 ) {
            long i = getArg( 0 ).eval().getIntValue();
            return new RealDataObj(
                     wm.getDouble( InteractiveWidgetBase.ATTR_VALUE+i ) );
        } else {
            Object o = wm.get( InteractiveWidgetBase.ATTR_VALUE );
            if ( o instanceof Double )
                return new RealDataObj( ((Double)o).doubleValue() );
            else
                return new IntDataObj( wm.getInt( InteractiveWidgetBase.ATTR_VALUE ) );
        }
    }

    public String getName() {
        return "getValue";
    }
}

class SetValueFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        DataObj o = getArg( 0 ).eval();
        if ( o instanceof IntDataObj )
            wm.setInt( InteractiveWidgetBase.ATTR_VALUE,
                       (int)o.getIntValue() );
        else if ( o instanceof RealDataObj )
            wm.setDouble( InteractiveWidgetBase.ATTR_VALUE,
                          o.getRealValue() );
        else
            wm.setString( InteractiveWidgetBase.ATTR_VALUE,
                          o.getStringValue() );
        return o;
    }

    public String getName() {
        return "setValue";
    }
}

class GetPointXFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        String attr = getArg( 0 ).eval().getStringValue();
        Point2D p = wm.getPoint( attr, null );
        return p==null?DataObj.NULL:new RealDataObj( p.getX() );
    }

    public String getName() {
        return "getPointX";
    }
}

class GetPointYFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        String attr = getArg( 0 ).eval().getStringValue();
        Point2D p = wm.getPoint( attr, null );
        return p==null?DataObj.NULL:new RealDataObj( p.getY() );
    }

    public String getName() {
        return "getPointY";
    }
}

class GetPointFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        String attr = getArg( 0 ).eval().getStringValue();
        Point2D p = wm.getPoint( attr, null );
        if ( p==null )
            return DataObj.NULL;
        else {
            ArrayDataObj a = new ArrayDataObj( 2 );
            a.setValue( 0, new RealDataObj( p.getX() ) );
            a.setValue( 1, new RealDataObj( p.getY() ) );
            return a;
        }
    }
    
    public String getName() {
        return "getPoint";
    }
}

class SetPointFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        String attr = getArg( 0 ).eval().getStringValue();
        ScriptNode arg1 = getArg( 1 );
        ScriptNode arg2 = getArg( 2 );
        double x, y;
        if ( arg2!=ScriptNode.NULL ) {
            x = arg1.eval().getRealValue();
            y = arg2.eval().getRealValue();
        } else {
            DataObj o = arg1.eval();
            if ( o instanceof ArrayDataObj ) {
                ArrayDataObj a = (ArrayDataObj)o;
                x = a.getValue( 0 ).getRealValue();
                y = a.getValue( 1 ).getRealValue();
            } else {
                x = o.getRealValue();
                y = 0.0;
            }
        }
        wm.setPoint( attr, new Point2D.Double( x, y ) );
        return DataObj.NULL;
    }

    public String getName() {
        return "setPoint";
    }
}

class GetColorFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        String attr = WidgetModel.ATTR_COLOR;
        if ( getArg( 0 )!=ScriptNode.NULL )
            attr = getArg( 0 ).eval().getStringValue();
        Color c = wm.getColor( attr );
        return new IntDataObj( c.getRGB() );
    }

    public String getName() {
        return "getColor";
    }
}

class SetColorFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        int rgb = (int)(getArg( 0 ).eval().getIntValue());
        Color c;
        String attr = WidgetModel.ATTR_COLOR;
        if ( getArg( 2 )!=ScriptNode.NULL ) {
            int r = rgb & 0xff;
            int g = (int)(getArg( 1 ).eval().getIntValue() & 0xff);
            int b = (int)(getArg( 2 ).eval().getIntValue() & 0xff);
            int a;
            if ( getArg( 3 )==ScriptNode.NULL )
                a = 0xff;
            else
                a = (int)(getArg( 3 ).eval().getIntValue() & 0xff);
            c = new Color( r, g, b, a );
            if ( getArg( 4 )!=ScriptNode.NULL )
                attr = getArg( 4 ).eval().getStringValue();
        } else {
            c = new Color( rgb & 0x00ffffff );
            if ( getArg( 1 )!=ScriptNode.NULL )
                attr = getArg( 1 ).eval().getStringValue();
        }
        wm.setColor( attr, c );
        return new IntDataObj( c.getRGB() );
    }

    public String getName() {
        return "setColor";
    }
}

class GetTextFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        return new StringDataObj( wm.getString( TextWidget.ATTR_TEXT ) );
    }

    public String getName() {
        return "getText";
    }
}

class SetTextFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        String s = getArg( 0 ).eval().getStringValue();
        Command cmd = new EditTextWidgetCommand( wm, s );
        cmd.execute( null );
        return new StringDataObj( s );
    }

    public String getName() {
        return "setText";
    }
}

class GraphAddPointFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        (new GraphAddPointCommand( wm,
                                   (int)getArg( 0 ).eval().getIntValue(),
                                   new Point2D.Double(
                                       getArg( 1 ).eval().getRealValue(),
                                       getArg( 2 ).eval().getRealValue() ) )
            ).execute( null );
        return DataObj.NULL;
    }

    public String getName() {
        return "addGraphPoint";
    }
}

class GraphClearFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        DataObj o = getArg( 0 ).eval();
        Command cmd;
        if ( o == DataObj.NULL )
            cmd = new GraphClearAllCommand( wm );
        else
            cmd = new GraphClearCommand( wm, (int)o.getIntValue() );
        cmd.execute( null );
        return DataObj.NULL;
    }

    public String getName() {
        return "clearGraph";
    }
}

class IsVisibleFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        return wm.getInt( WidgetModel.ATTR_HIDDEN )==0?ONE:ZERO;
    }

    public String getName() {
        return "isVisible";
    }
}

class SetVisibleFunctionNode extends WidgetFunctionNode {
    protected DataObj eval( WidgetModel wm ) {
        if ( getArg( 0 ).eval().isTrue() )
            wm.setInt( WidgetModel.ATTR_HIDDEN, 0 );
        else
            wm.setInt( WidgetModel.ATTR_HIDDEN, 1 );
        return DataObj.NULL;
    }

    public String getName() {
        return "setVisible";
    }
}

class StampNode extends WidgetFunctionNode {
    private FunctionTable ft = null;

    public void attach( FunctionTable ft ) {
        this.ft = ft;
    }

    protected WidgetPanel getStampPanel() {
        return ft.getInterpreter().getOutputPanel();
    }

    protected DataObj eval( WidgetModel wm ) {
        WidgetPanel wp = getStampPanel();
        if ( wp!=null )
            wp.stampWidget( wm );
        return DataObj.NULL;
    }

    public String getName() {
        return "stamp";
    }
}

class SetGroupVisibleFunctionNode extends BinaryFunctionNode {
    private FunctionTable ft = null;

    public void attach( FunctionTable ft ) {
        this.ft = ft;
    }

    protected Document getDoc() {
        return ft.getInterpreter().getDocument();
    }

    public DataObj eval() {
        Document doc = getDoc();
        String group = getArg( 0 ).eval().getStringValue();
        boolean hide = !getArg( 1 ).eval().isTrue();
        Command cmd = new HideGroupCommand( doc, group, hide );
        cmd.execute( null );
        return DataObj.NULL;
    }

    public String getName() {
        return "setGroupVisible";
    }
}

class ClearCanvasNode extends NoArgFunctionNode {
    private FunctionTable ft = null;

    public void attach( FunctionTable ft ) {
        this.ft = ft;
    }

    protected WidgetPanel getStampPanel() {
        return ft.getInterpreter().getOutputPanel();
    }

    public DataObj eval() {
        WidgetPanel wp = getStampPanel();
        if ( wp!=null )
            wp.clearStampCanvas();
        return DataObj.NULL;
    }

    public String getName() {
        return "clearCanvas";
    }
}

class CreateWidgetNode extends VarArgFunctionNode {
    private FunctionTable ft = null;

    public void attach( FunctionTable ft ) {
        this.ft = ft;
    }

    protected String getPanelID() {
        return ft.getInterpreter().getOutputPanel().getPanelID();
    }

    protected Document getDocument() {
        return ft.getInterpreter().getDocument();
    }

    protected ModelTable getModelTable() {
        return ft.getInterpreter().getScript().getModels();
    }

    public DataObj eval() {
        String cls = getArg( 0 ).eval().getStringValue();
        long x = getArg( 1 ).eval().getIntValue();
        long y = getArg( 2 ).eval().getIntValue();
        long w = getArg( 3 ).eval().getIntValue();
        long h = getArg( 4 ).eval().getIntValue();
        Widget proto = WidgetFactory.getPrototype( cls );
        Rectangle r = new Rectangle( (int)(x<0?0:x),
                                     (int)(y<0?0:y),
                                     (int)(w<1?1:w),
                                     (int)(h<1?1:h) );
        if ( proto!=null ) {
            CreateWidgetCommand cmd = new CreateWidgetCommand( r,
                                                               getDocument(),
                                                               proto,
                                                               getPanelID() );
            cmd.execute( null );
            Model model = cmd.getModel();
            if ( model!=null ) {
                ModelTable models = getModelTable();
                ModelTable.ModelEntry m = models.lookup( model.getName() );
                return new ModelDataObj( m );
            } else
                return DataObj.NULL;
        } else
            return DataObj.NULL;
    }

    public String getName() {
        return "createWidget";
    }
}


/*
 * Was macht diese Funktion? Sie liefert ein Array mit allen Widgets der Animationsanzeige.
 *
 * Zu dieser Funktion mu� angemerkt werden, da� es ein Workaround ist. Momentan werden zur
 * Compilierzeit (!) in die ModelTable die Widgets bzw. deren Models aufgenommen, die im Skript
 * referenziert werden (per <name>). Diese und nur diese sind in der ModelTable enthalten.
 * F�r diese Funktion mu� die ModelTable aber _alle_ Models der Animationswidgets enthalten.
 *
 * Der Workaround besteht nun darin, da� beim ersten Aufruf dieser Funktion die ModelTable mit
 * allen Models aus dem Dokument (die zu Animationswidgets geh�ren) gef�llt wird. Wobei nicht
 * ber�cksichtigt wird, da� sich auch zur Laufzeit des Skriptes die Models �ndern k�nnen (man
 * kann per Skript neue Widgets erzeugen).
 *
 * Daher mu� folgendes gemacht werden: die ModelTable darf nicht mehr vom Compiler mit Eintr�gen
 * beschickt werden, sondern vor dem Compilerlauf besorgt sich die Tabelle alle notwendigen
 * Models und ist au�erdem Listener des Documents, um jederzeit auf dem aktuellen Stand zu sein.
 * Danach f�llt in dieser Funktion die fillModelTable()-Methode weg.
 */
class AllWidgetsFunctionNode extends NoArgFunctionNode {
    protected PASCLInterpreter interpreter;
    private boolean initialized = false;

    public AllWidgetsFunctionNode( PASCLInterpreter interpreter ) {
        this.interpreter = interpreter;
    }

    protected void fillModelTable() {
        Document doc = interpreter.getDocument();
        Script script = interpreter.getScript();
        ModelTable models = script.getModels();

        Iterator i = doc.getIterator();
        while ( i.hasNext() ) {
            String key = (String)i.next();
            Model m = doc.get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel)m;
            Widget w = WidgetFactory.getPrototype( wm );
            if ( w==null || w instanceof PMWidget )
                continue;
            ModelTable.ModelEntry me = models.lookup( key );
            if ( me!=null )
                me.resolve( doc );
        }
    }

    public DataObj eval() {
        Document doc = interpreter.getDocument();
        Script script = interpreter.getScript();
        ModelTable models = script.getModels();

        if ( !initialized ) {
            fillModelTable();
            initialized = true;
        }

        Vector entries = models.getAllModelEntries();
        ArrayDataObj data = new ArrayDataObj( entries.size() );
        for ( int i=0; i<entries.size(); i++ ) {
            data.push( new ModelDataObj( (ModelTable.ModelEntry)entries.get( i ) ) );
        }
        return data;
    }

    public String toString() {
        return "<*>";
    }
}

class OnChangeFunctionNode extends WidgetFunctionNode {
    protected FunctionTable ft;

    public void attach( FunctionTable ft ) {
        this.ft = ft;
    }

    protected DataObj eval( WidgetModel wm ) {
        Script script = ft.getInterpreter().getScript();
        ScriptNode handler = getArg( 0 );
        if ( handler==null || handler==ScriptNode.NULL ) {
            script.removeModelEventHandler( wm );
        } else {
            script.addModelEventHandler( wm, handler );
        }
        return DataObj.NULL;
    }

    public String getName() {
        return "onChange";
    }
}

// ---- Messfunktionen ----

class MeasleSetupMeasurementNode extends NoArgFunctionNode {
    private MeasleManagerInterface mm = null;

    public void attach( FunctionTable ft ) {
        mm = Application.getMeasleManager();
    }

    public DataObj eval() {
        mm.setupMeasurement();
        return DataObj.NULL;
    }

    public String getName() {
        return "setupMeasurement";
    }
}

class MeasleStartMeasurementNode extends VarArgFunctionNode {
    private MeasleManagerInterface mm = null;

    public void attach( FunctionTable ft ) {
        mm = Application.getMeasleManager();
    }

    public DataObj eval() {
        DataObj o = getArg( 1 ).eval();
        double timing = getArg( 0 ).eval().getRealValue();
        if ( o==DataObj.NULL )
            mm.startMeasurement( timing );
        else {
            int samples = (int)o.getIntValue();
            mm.startMeasurement( timing, samples );
        }
        return DataObj.NULL;
    }

    public String getName() {
        return "startMeasurement";
    }
}

class MeasleStopMeasurementNode extends NoArgFunctionNode {
    private MeasleManagerInterface mm = null;

    public void attach( FunctionTable ft ) {
        mm = Application.getMeasleManager();
    }

    public DataObj eval() {
        mm.stopMeasurement();
        return DataObj.NULL;
    }

    public String getName() {
        return "stopMeasurement";
    }
}

class MeasleTidyupMeasurementNode extends NoArgFunctionNode {
    private MeasleManagerInterface mm = null;

    public void attach( FunctionTable ft ) {
        mm = Application.getMeasleManager();
    }

    public DataObj eval() {
        mm.tidyupMeasurement();
        return DataObj.NULL;
    }

    public String getName() {
        return "tidyupMeasurement";
    }
}

class MeasleDefineChannelsNode extends VarArgFunctionNode {
    private MeasleManagerInterface mm = null;

    public void attach( FunctionTable ft ) {
        mm = Application.getMeasleManager();
    }

    public DataObj eval() {
        Vector ch = new Vector();
        for ( int i=0; i<getArgCount(); i++ ) {
            DataObj o = getArg( i ).eval();
            if ( o instanceof ArrayDataObj ) {
                ArrayDataObj a = (ArrayDataObj)o;
                for ( int j=0; j<a.getSize(); j++ ) {
                    DataObj o2 = a.getValue( j );
                    if ( o2!=null && o2!=DataObj.NULL )
                        ch.add( o2.getStringValue() );
                }
            } else {
                ch.add( o.getStringValue() );
            }
        }
        mm.defineMeasurement( ch );
        return DataObj.NULL;
    }

    public String getName() {
        return "openMeasurementChannels";
    }
}

class MeasleGetMeasurementNode extends NoArgFunctionNode {
    private final static boolean DEBUG = false;
    private MeasleManagerInterface mm = null;

    public void attach( FunctionTable ft ) {
        mm = Application.getMeasleManager();
    }

    public DataObj eval() {
        double data[] = mm.getMeasurement();
        if ( data==null )
            return DataObj.NULL;
        else {
            if ( DEBUG ) {
                System.out.print( "getMeasurement:" );
                for ( int i=0; i<data.length; i++ ) {
                    System.out.print( " "+data[i] );
                }
                System.out.println( "" );
            }
            ArrayDataObj a = new ArrayDataObj( data.length );
            for ( int i=0; i<data.length; i++ ) {
                a.setValue( i, new RealDataObj( data[i] ) );
            }
            return a;
        }
    }

    public String getName() {
        return "getMeasurement";
    }
}

class MeasleGetChannelsNode extends NoArgFunctionNode {
    private MeasleManagerInterface mm = null;

    public void attach( FunctionTable ft ) {
        mm = Application.getMeasleManager();
    }

    public DataObj eval() {
        Vector v = mm.getChannelNames();
        if ( v==null || v.size()<=1 )
            return DataObj.NULL;
        else {
            ArrayDataObj a = new ArrayDataObj( v.size()-1 );
            for ( int i=1; i<v.size(); i++ ) {
                a.setValue( i-1, new StringDataObj( v.get( i ).toString() ) );
            }
            return a;
        }
    }

    public String getName() {
        return "getMeasurementChannels";
    }
}
