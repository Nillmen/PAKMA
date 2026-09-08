package de.uniwuerzburg.physik.pakma.pme.script;

public class Operators extends FunctionTable {
    public Operators( PASCLInterpreter interpreter ) {
        super( interpreter );
    }

    protected void setupFunctionTable() {
        put( new NotFunctionNode() );
        put( new AndFunctionNode() );
        put( new OrFunctionNode() );
        put( new XorFunctionNode() );
        put( new AddFunctionNode() );
        put( new SubFunctionNode() );
        put( new MultFunctionNode() );
        put( new DivFunctionNode() );
        put( new ModFunctionNode() );
        put( new PowerFunctionNode() );
        put( new ShiftLeftFunctionNode() );
        put( new ShiftRightFunctionNode() );
        put( new BinOrFunctionNode() );
        put( new BinAndFunctionNode() );
        put( new BinXorFunctionNode() );
        put( new BinNotFunctionNode() );
        put( new GTFunctionNode() );
        put( new LTFunctionNode() );
        put( new GEFunctionNode() );
        put( new LEFunctionNode() );
        put( new EQFunctionNode() );
        put( new NEFunctionNode() );
        put( new NegFunctionNode() );
        put( new AssignFunctionNode() );
        put( new MultAssignFunctionNode() );
        put( new DivAssignFunctionNode() );
        put( new CloneFunctionNode() );
    }
}

// ----------------------------------------------------------------------

class NotFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return arg.eval().isTrue()?FALSE:TRUE;
    }

    public String getName() {
        return "not";
    }
}

class AndFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        boolean val = larg.eval().isTrue() && rarg.eval().isTrue();
        return val?TRUE:FALSE;
    }

    public String getName() {
        return "and";
    }
}

class OrFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        boolean val = larg.eval().isTrue() || rarg.eval().isTrue();
        return val?TRUE:FALSE;
    }

    public String getName() {
        return "or";
    }
}

class XorFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        boolean val = larg.eval().isTrue() ^ rarg.eval().isTrue();
        return val?TRUE:FALSE;
    }

    public String getName() {
        return "xor";
    }
}

class AddFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        return larg.eval().op_add( rarg.eval() );
    }

    public String getName() {
        return "add";
    }
}

class SubFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        return larg.eval().op_sub( rarg.eval() );
    }

    public String getName() {
        return "sub";
    }
}

class MultFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        return larg.eval().op_mul( rarg.eval() );
    }

    public String getName() {
        return "mult";
    }
}

class DivFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        return larg.eval().op_div( rarg.eval() );
    }

    public String getName() {
        return "div";
    }
}

class ModFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        long val = larg.eval().getIntValue() % rarg.eval().getIntValue();
        return new IntDataObj( val );
    }

    public String getName() {
        return "mod";
    }
}

class PowerFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        double val = Math.pow( larg.eval().getRealValue(),
                               rarg.eval().getRealValue() );
        return new RealDataObj( val );
    }

    public String getName() {
        return "pow";
    }
}

class ShiftLeftFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        long val = larg.eval().getIntValue() << rarg.eval().getIntValue();
        return new IntDataObj( val );
    }

    public String getName() {
        return "shl";
    }
}

class ShiftRightFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        long val = larg.eval().getIntValue() >> rarg.eval().getIntValue();
        return new IntDataObj( val );
    }

    public String getName() {
        return "shr";
    }
}

class BinOrFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        long val = larg.eval().getIntValue() | rarg.eval().getIntValue();
        return new IntDataObj( val );
    }

    public String getName() {
        return "|";
    }
}

class BinAndFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        long val = larg.eval().getIntValue() & rarg.eval().getIntValue();
        return new IntDataObj( val );
    }

    public String getName() {
        return "&";
    }
}

class BinXorFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        long val = larg.eval().getIntValue() ^ rarg.eval().getIntValue();
        return new IntDataObj( val );
    }

    public String getName() {
        return "^";
    }
}

class BinNotFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return new IntDataObj( ~arg.eval().getIntValue() );
    }

    public String getName() {
        return "~";
    }
}

// ----------------------------------------------------------------

class GTFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        int cmp = larg.eval().op_cmp( rarg.eval() );
        return cmp>0?TRUE:FALSE;
    }

    public String getName() {
        return ">";
    }
}

class LTFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        int cmp = larg.eval().op_cmp( rarg.eval() );
        return cmp<0?TRUE:FALSE;
    }

    public String getName() {
        return "<";
    }
}

class GEFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        int cmp = larg.eval().op_cmp( rarg.eval() );
        return cmp>=0?TRUE:FALSE;
    }

    public String getName() {
        return ">=";
    }
}

class LEFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        int cmp = larg.eval().op_cmp( rarg.eval() );
        return cmp<=0?TRUE:FALSE;
    }

    public String getName() {
        return "<=";
    }
}

class EQFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        int cmp = larg.eval().op_cmp( rarg.eval() );
        return cmp==0?TRUE:FALSE;
    }

    public String getName() {
        return "=";
    }
}

class NEFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        int cmp = larg.eval().op_cmp( rarg.eval() );
        return cmp!=0?TRUE:FALSE;
    }

    public String getName() {
        return "<>";
    }
}

class NegFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        return arg.eval().op_neg();
    }

    public String getName() {
        return "neg";
    }
}

class AssignFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        DataObj retval = rarg.eval();
        if ( larg instanceof LValueScriptNode )
            ((LValueScriptNode)larg).setValue( retval );
        else if ( larg instanceof VarArgFunctionNode ) {
            VarArgFunctionNode va = (VarArgFunctionNode)larg;
            int size = va.getArgCount();
            if ( retval instanceof ArrayDataObj ) {
                ArrayDataObj a = (ArrayDataObj)retval;
                for ( int i=0; i<size; i++ ) {
                    ScriptNode node = va.getArg( i );
                    if ( node instanceof LValueScriptNode ) {
                        ((LValueScriptNode)node).setValue( a.getValue( i ) );
                    }
                }
            } else {
                for ( int i=0; i<size; i++ ) {
                    ScriptNode node = va.getArg( i );
                    if ( node instanceof LValueScriptNode ) {
                        ((LValueScriptNode)node).setValue( retval );
                    }
                }
            }            
        }
        return retval;
    }

    public String getName() {
        return ":=";
    }
}

class MultAssignFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        DataObj retval = larg.eval().op_mul( rarg.eval() );
        if ( larg instanceof LValueScriptNode )
            ((LValueScriptNode)larg).setValue( retval );
        return retval;
    }

    public String getName() {
        return "*=";
    }
}

class DivAssignFunctionNode extends BinaryFunctionNode {
    public DataObj eval() {
        DataObj retval = larg.eval().op_div( rarg.eval() );
        if ( larg instanceof LValueScriptNode )
            ((LValueScriptNode)larg).setValue( retval );
        return retval;
    }

    public String getName() {
        return "/=";
    }
}

class CloneFunctionNode extends UnaryFunctionNode {
    public DataObj eval() {
        DataObj retval = arg.eval();
        if ( retval instanceof ArrayDataObj )
            retval = deepcopy( (ArrayDataObj)retval );
        return retval;
    }

    protected DataObj deepcopy( ArrayDataObj array ) {
        array = (ArrayDataObj)array.clone();
        Object a[] = array.toArray();
        for ( int i=0; i<a.length; i++ ) {
            Object o = a[i];
            if ( o instanceof ArrayDataObj )
                array.setValue( i, deepcopy( (ArrayDataObj)o ) );
        }
        return array;
    }

    public String getName() {
        return "'";
    }
}


