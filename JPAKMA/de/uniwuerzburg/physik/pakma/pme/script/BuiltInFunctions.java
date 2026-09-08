package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.*;
import java.text.*;
import java.io.*;

public class BuiltInFunctions extends FunctionTable {
    public BuiltInFunctions( PASCLInterpreter interpreter ) {
        super( interpreter );
    }

    protected void setupFunctionTable() {
        put( new TypeOfFunctionNode() );

        put( new SinFunctionNode() );
        put( new CosFunctionNode() );
        put( new TanFunctionNode() );
        put( new ArcSinFunctionNode() );
        put( new ArcCosFunctionNode() );
        put( new ArcTanFunctionNode() );
        put( new ArcTan2FunctionNode() );
        put( new SqrtFunctionNode() );
        put( new ExpFunctionNode() );
        put( new LogFunctionNode() );
        put( new Log10FunctionNode() );
        put( new AbsFunctionNode() );
        put( new SgnFunctionNode() );
        put( new RoundFunctionNode() );

        put( new FormatFunctionNode() );
        put( new SliceFunctionNode() );
        put( new LengthFunctionNode() );

        put( new IncFunctionNode() );
        put( new DecFunctionNode() );
        put( new DefinedFunctionNode() );

        put( new IntFunctionNode() );
        put( new RealFunctionNode() );
        put( new StringFunctionNode() );

        put( new RandomFunctionNode() );
        put( new RandomizeFunctionNode() );
        put( new ConsolePrintFunctionNode() );
        put( new ConsolePrintlnFunctionNode() );
        put( new DebugPrintFunctionNode() );
        put( new DebugPrintlnFunctionNode() );

        put( new TimeFunctionNode() );
        put( new WaitFunctionNode() );
        put( new SetTimestepFunctionNode() );
        put( new YieldFunctionNode() );
        put( new OnEventFunctionNode() );
        put( new EvalFunctionNode() );

        put( new PushFunctionNode() );
        put( new PopFunctionNode() );
        put( new MinFunctionNode() );
        put( new MaxFunctionNode() );
        put( new SortFunctionNode() );
    }
}

// ----------------------------------------------------------------------

class TypeOfFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new StringDataObj( arg.eval().getType() );
    }

    public String getName() {
        return "typeof";
    }
}

// ----------------------------------------------------------------------

class SinFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.sin( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "sin";
    }
}

class CosFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.cos( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "cos";
    }
}

class TanFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.tan( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "tan";
    }
}

class ArcSinFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.asin( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "asin";
    }
}

class ArcCosFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.acos( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "acos";
    }
}

class ArcTanFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.atan( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "atan";
    }
}

class ArcTan2FunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.atan2( larg.eval().getRealValue(),
                                            rarg.eval().getRealValue() ) );
    }

    public String getName() {
        return "atan2";
    }
}

class SqrtFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.sqrt( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "sqrt";
    }
}

class ExpFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.exp( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "exp";
    }
}

class LogFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.log( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "log";
    }
}

class Log10FunctionNode extends UnaryFunctionNode {
    private final static double LN10 = Math.log( 10.0 );
    public DataObj eval() {
        return new RealDataObj( Math.log( arg.eval().getRealValue() )/LN10 );
    }

    public String getName() {
        return "log10";
    }
}

class AbsFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.abs( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "abs";
    }
}

class SgnFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        double value = arg.eval().getRealValue();
        DataObj sgn;
        if ( value<0.0 )
            sgn = RealDataObj.MINUS_ONE;
        else if ( value>0.0 )
            sgn = RealDataObj.PLUS_ONE;
        else
            sgn = RealDataObj.ZERO;
        return sgn;
    }

    public String getName() {
        return "sgn";
    }
}

class RoundFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( Math.rint( arg.eval().getRealValue() ) );
    }

    public String getName() {
        return "round";
    }
}

class FormatFunctionNode extends BinaryFunctionNode {
    private static Hashtable formats = null;

    public void attach( FunctionTable ft ) {
        formats = null;
    }
    
    private NumberFormat getFormat( String s ) {
        if ( formats==null )
            formats = new Hashtable();
        NumberFormat nf = (NumberFormat)formats.get( s );
        if ( nf==null ) {
            try {
                nf = new DecimalFormat( s );
                formats.put( s, nf );
            } catch ( Exception e ) {
                return NumberFormat.getInstance();
            }
        }
        return nf;
    }

    public DataObj eval() {
        String retval;
        NumberFormat prev = RealDataObj.getNumberFormat();
        if ( rarg==ScriptNode.NULL ) {
            RealDataObj.setNumberFormat( getFormat( larg.eval().getStringValue() ) );
            if ( prev instanceof DecimalFormat )
                retval = ((DecimalFormat)prev).toPattern();
            else
                return DataObj.NULL;
        } else {
            try {
                RealDataObj.setNumberFormat( getFormat( larg.eval().getStringValue() ) );
                retval = rarg.eval().getStringValue();
            } finally {
                RealDataObj.setNumberFormat( prev );
            }
        }
        return new StringDataObj( retval );
    }

    public String getName() {
        return "format";
    }
}

class SliceFunctionNode extends VarArgFunctionNode {
    public DataObj eval() {
        DataObj d = getArg( 0 ).eval();
        DataObj i = getArg( 1 ).eval();
        DataObj c = getArg( 2 ).eval();

        if ( d==DataObj.NULL )
            return DataObj.NULL;
        else if ( d instanceof ArrayDataObj ) {
            ArrayDataObj a = (ArrayDataObj)d;
            int from = i==DataObj.NULL?0:(int)i.getIntValue();
            int count = i==DataObj.NULL?a.getSize():(int)c.getIntValue();
            if ( count<0 ) {
                from += count;
                count = -count;
            }
            ArrayDataObj retval = new ArrayDataObj( count );
            for ( int idx=0; count-->0; idx++ )
                retval.setValue( idx, a.getValue( from++ ) );
            return retval;
        } else {
            String str = d.getStringValue();
            int from = i==DataObj.NULL?0:(int)i.getIntValue();
            int count = c==DataObj.NULL?str.length():(int)c.getIntValue();
            if ( from<0 || from>str.length() )
                from = 0;
            int to = from+count;
            if ( to<from || to>str.length() )
                to = str.length();
            try {
                str = str.substring( from, to );
            } catch ( Exception e ) {
            }

            return new StringDataObj( str );
        }
    }

    public String getName() {
        return "slice";
    }
}

class LengthFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        DataObj o = arg.eval();
        int len = 0;

        if ( o==DataObj.NULL )
            return DataObj.NULL;
        else if ( o instanceof ArrayDataObj )
            len = (int)o.getIntValue();
        else
            len = o.getStringValue().length();
        return new IntDataObj( len );
    }

    public String getName() {
        return "length";
    }
}

class IncFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        DataObj inc = rarg==ScriptNode.NULL?FunctionNode.ONE:rarg.eval();
        DataObj retval = larg.eval().op_add( inc );
        if ( larg instanceof LValueScriptNode )
            ((LValueScriptNode)larg).setValue( retval );
        return retval;
    }

    public String getName() {
        return "inc";
    }
}

class DecFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        DataObj dec = rarg==ScriptNode.NULL?FunctionNode.ONE:rarg.eval();
        DataObj retval = larg.eval().op_sub( dec );
        if ( larg instanceof LValueScriptNode )
            ((LValueScriptNode)larg).setValue( retval );
        return retval;
    }

    public String getName() {
        return "dec";
    }
}

abstract class RandomizerFunctionNode extends UnaryFunctionNode {
    protected static Random rnd = new Random();
}

class RandomFunctionNode extends RandomizerFunctionNode {
    public DataObj eval() {
        double val = (arg!=ScriptNode.NULL)?arg.eval().getRealValue():1.0;
        return new RealDataObj( rnd.nextDouble()*val );
    }

    public String getName() {
        return "random";
    }
}

class RandomizeFunctionNode extends RandomizerFunctionNode {
    public DataObj eval() {
        if ( arg!=ScriptNode.NULL )
            rnd.setSeed( arg.eval().getIntValue() );
        else
            rnd = new Random();
        return DataObj.NULL;
    }

    public String getName() {
        return "randomize";
    }
}

class SetTimestepFunctionNode extends UnaryFunctionNode {
    protected FunctionTable ft;

    public void attach( FunctionTable ft ) {
        this.ft = ft;
    }

    public DataObj eval() {
        DataObj retval = new IntDataObj( ft.getInterpreter().getTimestep() );
        ft.getInterpreter().setTimestep( arg.eval().getIntValue() );
        return retval;
    }

    public String getName() {
        return "setTimestep";
    }
}

class TimeFunctionNode extends NoArgFunctionNode {
    protected FunctionTable ft;

    public void attach( FunctionTable ft ) {
        this.ft = ft;
    }

    public DataObj eval() {
        return new IntDataObj( ft.getInterpreter().getTimestamp() );
    }

    public String getName() {
        return "time";
    }
}

class YieldFunctionNode extends NoArgFunctionNode {
    public DataObj eval() {
        Thread.yield();
        return DataObj.NULL;
    }

    public String getName() {
        return "yield";
    }
}

class WaitFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        long delay = arg.eval().getIntValue();
        if ( delay>0 ) {
            try {
                Thread.sleep( delay );
            } catch( InterruptedException e ) {
            }
        }
        return DataObj.NULL;
    }

    public String getName() {
        return "wait";
    }
}

abstract class ConsoleFunctionNode extends VarArgFunctionNode {
    protected FunctionTable ft;

    public void attach( FunctionTable ft ) {
        this.ft = ft;
    }
}

class ConsolePrintFunctionNode extends ConsoleFunctionNode {
    public void evalArg( ScriptNode node ) {
        print( (node==ScriptNode.NULL||node==null)
               ?""
               :node.eval().getStringValue() );
    }

    protected void print( String s ) {
        ft.getInterpreter().printConsole( s );
    }

    public String getName() {
        return "print";
    }
}

class ConsolePrintlnFunctionNode extends ConsolePrintFunctionNode {
    public DataObj eval() {
        super.eval();
        println( "" );
        return DataObj.NULL;
    }

    protected void println( String s ) {
        ft.getInterpreter().printlnConsole( s );
    }

    public String getName() {
        return "println";
    }
}

class DebugPrintFunctionNode extends ConsolePrintFunctionNode {
    protected void print( String s ) {
        System.out.print( s );
    }

    public String getName() {
        return "_print";
    }
}

class DebugPrintlnFunctionNode extends ConsolePrintlnFunctionNode {
    protected void println( String s ) {
        System.out.println( s );
    }

    public String getName() {
        return "_println";
    }
}

class DefinedFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return (arg.eval()==DataObj.NULL)?FALSE:TRUE;
    }

    public String getName() {
        return "defined";
    }
}

class IntFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new IntDataObj( arg.eval().getIntValue() );
    }

    public String getName() {
        return "int";
    }
}

class RealFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new RealDataObj( arg.eval().getRealValue() );
    }

    public String getName() {
        return "real";
    }
}

class StringFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new StringDataObj( arg.eval().getStringValue() );
    }

    public String getName() {
        return "string";
    }
}

// ----------------------------------------------------------------

class PushFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        DataObj retval;
        DataObj stack = larg.eval();

        if ( stack instanceof ArrayDataObj ) {
            ((ArrayDataObj)stack).push( rarg.eval() );
            retval = stack;
        } else if ( larg instanceof LValueScriptNode ) {
            ((LValueScriptNode)larg).setValue( stack=new ArrayDataObj() );
            ((ArrayDataObj)stack).push( rarg.eval() );
            retval = stack;
        } else
            retval = DataObj.NULL;

        return retval;
    }

    public String getName() {
        return "push";
    }
}

class PopFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        DataObj retval;
        DataObj stack = arg.eval();

        if ( stack instanceof ArrayDataObj )
            retval = ((ArrayDataObj)stack).pop();
        else if ( arg instanceof LValueScriptNode ) {
            // da es ein Skalar ist, dann wird er auf NULL
            // gesetzt, damit das Konstrukt
            //   while stack do
            //     pop( stack )
            // nicht zur Endlosschleife wird, falls die Variable
            // stack kein Array sein sollte
            ((LValueScriptNode)arg).setValue( DataObj.NULL );
            retval = stack;
        } else
            retval = DataObj.NULL;

        return retval;
    }

    public String getName() {
        return "pop";
    }
}

abstract class MinMaxFunctionNode extends VarArgFunctionNode {
    public DataObj eval() {
        DataObj retval = calc( getArg( 0 ).eval() );
        for ( int i=1; i<getArgCount(); i++ ) {
            DataObj tmp = calc( getArg( i ).eval() );
            if ( op_cmp( tmp, retval ) )
                retval = tmp;
        }
        return retval;
    }

    protected DataObj calc( DataObj obj ) {
        if ( obj instanceof ArrayDataObj ) {
            Object a[] = ((ArrayDataObj)obj).toArray();
            if ( a.length>0 ) {
                DataObj retval = (DataObj)a[0];
                for ( int i=1; i<a.length; i++ ) {
                    DataObj o = (DataObj)a[i];
                    if ( o instanceof ArrayDataObj )
                        o = calc( o );
                    if ( op_cmp( o, retval ) )
                        retval = o;
                }
                return retval;
            } else
                return DataObj.NULL;
        } else
            return obj;
    }

    abstract protected boolean op_cmp( DataObj a, DataObj b );
}

class MinFunctionNode extends MinMaxFunctionNode {
    protected boolean op_cmp( DataObj a, DataObj b ) {
        return a.op_cmp( b )<0;
    }

    public String getName() {
        return "min";
    }
}

class MaxFunctionNode extends MinMaxFunctionNode {
    protected boolean op_cmp( DataObj a, DataObj b ) {
        return a.op_cmp( b )>0;
    }

    public String getName() {
        return "max";
    }
}

class SortFunctionNode extends VarArgFunctionNode {
    public DataObj eval() {
        switch ( getArgCount() ) {
        case 0:
            return DataObj.NULL;
        case 1:
            return sort( getArg( 0 ).eval() );
        default:
            DataObj[] a = new DataObj[ getArgCount() ];
            for ( int i=0; i<getArgCount(); i++ )
                a[i] = getArg( i ).eval();
            Arrays.sort( a );
            return new ArrayDataObj( a );
        }
    }

    protected DataObj sort( DataObj obj ) {
        if ( obj instanceof ArrayDataObj ) {
            Object[] tmp = ((ArrayDataObj)obj).toArray();
            Arrays.sort( tmp );
            return new ArrayDataObj( tmp );
        } else
            return obj;
    }

    public String getName() {
        return "sort";
    }
}

class OnEventFunctionNode extends VarArgFunctionNode {
    protected FunctionTable ft;

    public void attach( FunctionTable ft ) {
        this.ft = ft;
    }

    public DataObj eval() {
        Script script = ft.getInterpreter().getScript();
        String event = getArg( 0 ).eval().getStringValue();
        ScriptNode handler = getArg( 1 );
        if ( event==null )
            return DataObj.NULL;
        if ( handler==null || handler==ScriptNode.NULL ) {
            script.removeEventHandler( event );
        } else {
            script.setEventHandler( event, handler );
        }
        return DataObj.NULL;
    }

    public String getName() {
        return "onEvent";
    }   
}

class EvalFunctionNode extends VarArgFunctionNode {
    protected FunctionTable ft;
    private static Hashtable parsed = null;
    private static LinkedList history = null;
    
    private static class CompiledScript {
        public String expr;
        public ScriptNode node;
    }

    private ScriptNode getNode( String s ) {
        if ( parsed==null ) {
            parsed = new Hashtable();
            history = new LinkedList();
        }
        CompiledScript cs = (CompiledScript)parsed.get( s );
        return cs!=null?cs.node:null;
    }

    private void saveNode( String s, ScriptNode n ) {
        CompiledScript cs = (CompiledScript)parsed.get( s );
        if ( cs!=null ) {
            cs.node = n;
        } else {
            cs = new CompiledScript();
            cs.expr = s;
            cs.node = n;
            if ( history.size()>=16 ) {
                CompiledScript clear = (CompiledScript)history.removeLast();
                parsed.remove( clear.expr );
            }
            parsed.put( s, cs );
            history.addFirst( cs );
        }
    }
    
    public void attach( FunctionTable ft ) {
        this.ft = ft;
        parsed = null;
        history = null;
    }

    public DataObj eval() {
        ScriptNode sn = getArg( 0 );
        if ( sn==ScriptNode.NULL )
            return DataObj.NULL;

        String expr = sn.eval().getStringValue();
        DataObj retval = DataObj.NULL;
        ScriptNode node = getNode( expr );
        if ( node==null ) {
            try {
                PASCLInterpreter i = ft.getInterpreter();
                Reader rd = new StringReader( expr );
                PASCLScanner s = new PASCLScanner( rd );
                PASCLParser p = new PASCLParser( i.getScript(), i, s );
                node = p.parseOnly();
                if ( p.getErrorCount()>0 ) {
                    ScriptNode arg1 = getArg( 1 );
                    if ( arg1!=ScriptNode.NULL && (arg1 instanceof VarScriptNode) ) {
                        String str = String.valueOf( p.getErrorCount() )+" Error(s)";
                        ((VarScriptNode)arg1).setValue( new StringDataObj( str ) );
                    }
                } else {
                    saveNode( expr, node );
                    retval = node.eval();
                }
            } catch ( Exception e ) {
                if ( getArg( 1 ) instanceof VarScriptNode ) {
                    String s = e.getMessage();
                    DataObj res = new StringDataObj( s==null?"Error":s );
                    ((VarScriptNode)getArg( 1 )).setValue( res );
                }
            }
        } else {
            retval = node.eval();
        }
        return retval;
    }

    public String getName() {
        return "eval";
    }   
}
