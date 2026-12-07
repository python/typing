.. _directives:

Type checker directives
=======================

.. _`assert-type`:

``assert_type()``
-----------------

The function ``typing.assert_type(val, typ)`` allows users to
ask a static type checker to confirm that the inferred type of *val*
is :term:`equivalent` to *typ*.

When a type checker encounters a call to ``assert_type()``, it
should emit an error if the value is not of the specified type::

    def greet(name: str) -> None:
        assert_type(name, str)  # OK, inferred type of `name` is `str`
        assert_type(name, int)  # type checker error

If the two types are :term:`equivalent` but syntactically different,
the type checker may reject the ``assert_type()`` call::

  from typing import assert_type, Literal

  def greet(name: str) -> None:
      assert_type(name, str | Literal["spam"])  # type checker may error

Type checkers should aim to minimize cases where they reject
``assert_type()`` calls that use equivalent types.

The second argument must be a valid :term:`type expression`.

.. _`reveal-type`:

``reveal_type()``
-----------------

The function ``reveal_type(obj)`` makes type checkers
reveal the inferred static type of an expression.

When a static type checker encounters a call to this function,
it should emit a diagnostic with the type of the argument. For example::

  x: int = 1
  reveal_type(x)  # Revealed type is "builtins.int"

.. _`type-ignore`:

``# type: ignore`` comments
---------------------------

The special comment ``# type: ignore`` is used to silence type checker
errors.

The ``# type: ignore`` comment should be put on the line that the
error refers to::

  import http.client
  errors = {
      'not_found': http.client.NOT_FOUND  # type: ignore
  }

A ``# type: ignore`` comment on a line by itself at the top of a file,
before any docstrings, imports, or other executable code, silences all
errors in the file. Blank lines and other comments, such as shebang
lines and coding cookies, may precede the ``# type: ignore`` comment.

In some cases, linting tools or other comments may be needed on the same
line as a type comment. In these cases, the type comment should be before
other comments and linting markers:

  # type: ignore # <comment or other marker>

The form ``# type: ignore[...]`` may be used to suppress only type errors with a
given error code, though support for this is optional and may vary by type checker:

- Given ``# type: ignore[my_code1]``, a type checker may ignore the error code
  ``my_code1`` and choose to treat this form as equivalent to ``# type: ignore``.
- Alternatively, given ``# type: ignore[my_code1]`` a type checker may suppress the
  error only if the error cause matches the error code ``my_code1``.
- A bare ``# type: ignore`` must always suppress all type errors.

.. _`cast`:

``cast()``
----------

Occasionally the type checker may need a different kind of hint: the
programmer may know that an expression is of a more constrained type
than a type checker may be able to infer.  For example::

  from typing import cast

  def find_first_str(a: list[object]) -> str:
      index = next(i for i, x in enumerate(a) if isinstance(x, str))
      # We only get here if there's at least one string in a
      return cast(str, a[index])

Some type checkers may not be able to infer that the type of
``a[index]`` is ``str`` and only infer ``object`` or ``Any``, but we
know that (if the code gets to that point) it must be a string.  The
``cast(t, x)`` call tells the type checker that we are confident that
the type of ``x`` is ``t``. ``t`` must be a valid :term:`type expression`.
At runtime a cast always returns the
expression unchanged -- it does not check the type, and it does not
convert or coerce the value.

.. _`if-type-checking`:

``TYPE_CHECKING``
-----------------

Sometimes there's code that must be seen by a type checker (or other
static analysis tools) but should not be executed.  For such
situations the ``typing`` module defines a constant,
``TYPE_CHECKING``, that is considered ``True`` during type checking
(or other static analysis) but ``False`` at runtime.  Example::

  import typing

  if typing.TYPE_CHECKING:
      import expensive_mod

  def a_func(arg: 'expensive_mod.SomeClass') -> None:
      a_var: expensive_mod.SomeClass = arg
      ...

(Note that the type annotation must be enclosed in quotes, making it a
"forward reference", to hide the ``expensive_mod`` reference from the
interpreter runtime.  In the variable annotation no quotes are needed.)

This approach may also be useful to handle import cycles.

.. _`no-type-check`:

``@no_type_check``
------------------

The ``@typing.no_type_check`` decorator may be supported by type checkers
for functions and classes.

If a type checker supports the ``no_type_check`` decorator for functions, it
should suppress all type errors for the ``def`` statement and its body including
any nested functions or classes. It should also ignore all parameter
and return type annotations and treat the function as if it were unannotated.

The behavior for the ``no_type_check`` decorator when applied to a class is
left undefined by the typing spec at this time.

.. _`version-and-platform-checks`:

Version and platform checking
-----------------------------

Type checkers should understand code paths as definitely reachable or not reachable
due to comparison tests against these symbols:

* ``sys.version_info``
* ``sys.platform``
* ``sys.implementation.version``
* ``sys.implementation.name``

Type checkers should support combining these checks with:

* A ``not`` unary operator
* An ``and`` or ``or`` binary operator

Type checkers are only required to support the fully qualified form
(e.g., ``sys.platform``). Support for aliases or import variants
(e.g., ``from sys import platform``) is not required, though type checkers may
choose to support them.

The comparison patterns for these variables are described in more detail in the
following paragraphs.

sys.version_info checks
^^^^^^^^^^^^^^^^^^^^^^^^

Type checkers should support the following comparison patterns:

* ``sys.version_info >= <2-tuple>``
* ``sys.version_info < <2-tuple>``

where ``<2-tuple>`` is a literal tuple of two literal integers.

Required support is limited to comparisons against literal two-element tuples.
Type checkers may choose to also support comparisons against three-element tuple
literals: ``sys.version_info >= <3-tuple>``. Type checkers are not expected to
support comparisons with named attributes of ``sys.version_info``.

.. code-block:: python
   :caption: Examples of ``sys.version_info`` checks
   :emphasize-lines: 2,4

   import sys
   if sys.version_info >= (3, 13):
       # Python 3.13+
   elif sys.version_info < (3, 11):
       # Python 3.10 and lower
   else:
       # Python 3.11, 3.12

sys.platform checks
^^^^^^^^^^^^^^^^^^^

Type checkers should support the following comparison patterns:

* ``sys.platform == <string literal>``
* ``sys.platform != <string literal>``
* ``sys.platform.startswith(<string literal>)``
* ``sys.platform in <literal tuple of string literals>``
* ``sys.platform in <literal set of string literals>``
* ``sys.platform in <literal list of string literals>``
* ``sys.platform not in <literal tuple of string literals>``
* ``sys.platform not in <literal set of string literals>``
* ``sys.platform not in <literal list of string literals>``

Common values: ``"linux"``, ``"darwin"``, ``"win32"``, ``"emscripten"``,
``"wasi"``

The membership checks ``in`` and ``not in`` only support simple containment
testing with a literal tuple, literal set, or literal list of literal strings.

.. code-block:: python
   :caption: Examples of ``sys.platform`` checks
   :emphasize-lines: 2,4,6,8

   import sys
   if sys.platform == "win32":
       # Windows-specific definitions
   elif sys.platform in ("linux", "darwin"):
       # Platform-specific stubs for Linux and macOS
   elif sys.platform.startswith("freebsd"):
       # FreeBSD-specific stubs, including versions such as "freebsd8"
   if sys.platform not in ["wasi", "emscripten"]:
       # Stubs for platforms other than WASI and Emscripten


sys.implementation.name checks
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Type checkers should support these comparison patterns with
``sys.implementation.name``:

* ``sys.implementation.name == <string literal>``
* ``sys.implementation.name != <string literal>``
* ``sys.implementation.name in <literal tuple of string literals>``
* ``sys.implementation.name in <literal set of string literals>``
* ``sys.implementation.name in <literal list of string literals>``
* ``sys.implementation.name not in <literal tuple of string literals>``
* ``sys.implementation.name not in <literal set of string literals>``
* ``sys.implementation.name not in <literal list of string literals>``

Default value: ``"cpython"``, unless configured otherwise.

Common values: ``"cpython"``, ``"pypy"``, ``"micropython"``, ``"graalpy"``,
``"ironpython"``

.. code-block:: python
   :caption: Examples of ``sys.implementation.name`` checks
   :emphasize-lines: 2,4

   import sys
   if sys.implementation.name == "cpython":
       # CPython-specific stub
   if sys.implementation.name == "micropython":
       # MicroPython-specific stub


sys.implementation.version checks
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The value of ``sys.implementation.version`` is a tuple, in a similar format as
``sys.version_info``. However, it represents the version of the
*Python implementation* rather than the version of the *Python language*. This has
a distinct meaning from the specific version of the Python language to which the
currently running interpreter conforms.

For CPython (``sys.implementation.name == "cpython"``) this is the same as
``sys.version_info``.
For other Python implementations the value of ``sys.implementation.version`` may
be specified in the type checker configuration or discovered at runtime.
If the type checker is configured to use a non-CPython implementation, but its
version is neither specified in the configuration nor discovered at runtime,
the type checker should report an error. It may report the error when processing
the configuration or when it encounters a check of
``sys.implementation.version``.

Type checkers should support the following comparison patterns:

* ``sys.implementation.version >= <2-tuple>``
* ``sys.implementation.version < <2-tuple>``

Required support is limited to comparisons against literal two-element tuples.
Type checkers may choose to also support comparisons against three-element tuple
literals of ``sys.implementation.version``. 
Type checkers are not required to support comparisons against named attributes 
of ``sys.implementation.version``.

.. code-block:: python
   :caption: Examples of ``sys.implementation.version`` checks
   :emphasize-lines: 2,4

   import sys
   if sys.implementation.name == "pypy" and sys.implementation.version >= (7, 3):
       # PyPy version 7.3 and above
   elif sys.implementation.name == "micropython" and sys.implementation.version >= (1, 24):
       # MicroPython version 1.24 and above


os.name checks
^^^^^^^^^^^^^^

Type checkers may optionally support comparisons of ``os.name`` with string
literals.

* ``os.name == <string literal>``
* ``os.name != <string literal>``

.. code-block:: python
   :caption: Example of an ``os.name`` check
   :emphasize-lines: 3

   import os

   if os.name == "posix":
       # POSIX-specific code

Optional extensions
^^^^^^^^^^^^^^^^^^^

Support for additional comparison patterns and syntax forms is optional.
For example, type checkers are not required to support the following forms:

.. code-block:: python
   :caption: Examples of forms that type checkers are not required to support
   :emphasize-lines: 4,6,8

   import sys
   from sys import platform

   if "".join(reversed(sys.platform)) == "xunil":
       # Comparison using a computed value
   if platform == "linux":
       # Comparison using an imported alias
   if "win" not in sys.platform:
       # Substring membership test against sys.platform

Configuration
^^^^^^^^^^^^^

Type checkers should be able to retrieve the information from the Python
implementation's runtime environment, or provide configuration or CLI options
to specify target ``sys.version_info``, ``sys.platform``,
``sys.implementation.name`` and ``sys.implementation.version``.

============================== ======================== ============= =====================================
Symbol                         Suggested Format         Example       Suggested Default
============================== ======================== ============= =====================================
``sys.version_info``           string ``"major.minor"`` ``"3.11"``    The version of the Python interpreter
                                                                      used to run the type checker.
``sys.platform``               lowercase string         ``"linux"``   The platform of the Python interpreter
                                                                      used to run the type checker.
``sys.implementation.name``    lowercase string         ``"cpython"`` ``"cpython"`` unless configured
                                                                      otherwise.
``sys.implementation.version`` string ``"major.minor"`` ``"3.14"``    On CPython, default to the value used
                                                                      for ``sys.version_info``. On other
                                                                      implementations, the value should be
                                                                      provided in configuration or 
                                                                      otherwise inferred. 
============================== ======================== ============= =====================================

The configuration options should allow users to specify the target values for these
symbols, so that type checkers can evaluate the version and platform checks
correctly. The exact mechanism and names for these configuration options are
implementation-specific and defined by each type checker.

.. _`deprecated`:

``@deprecated``
---------------

(Originally specified in :pep:`702`.)

The :py:func:`warnings.deprecated`
decorator can be used on a class, function or method to mark it as deprecated.
This includes :class:`typing.TypedDict` and :class:`typing.NamedTuple` definitions.
With overloaded functions, the decorator may be applied to individual overloads,
indicating that the particular overload is deprecated. The decorator may also be
applied to the overload implementation function, indicating that the entire function
is deprecated.

The decorator takes the following arguments:

* A required positional-only argument representing the deprecation message.
* Two keyword-only arguments, ``category`` and ``stacklevel``, controlling
  runtime behavior. These are not relevant to type checker behavior so they are
  not further described in this specification.

The positional-only argument is of type ``str`` and contains a message that should
be shown by the type checker when it encounters a usage of the decorated object.
Tools may clean up the deprecation message for display, for example
by using :func:`inspect.cleandoc` or equivalent logic.
The message must be a string literal.
The content of deprecation messages is up to the user, but it may include the version
in which the deprecated object is to be removed, and information about suggested
replacement APIs.

Type checkers should produce a diagnostic whenever they encounter a usage of an
object marked as deprecated. For deprecated overloads, this includes all calls
that resolve to the deprecated overload.
For deprecated classes and functions, this includes:

* References through module, class, or instance attributes (``module.deprecated_object``,
  ``module.SomeClass.deprecated_method``, ``module.SomeClass().deprecated_method``)
* Any usage of deprecated objects in their defining module
  (``x = deprecated_object()`` in ``module.py``)
* If ``import *`` is used, usage of deprecated objects from the
  module (``from module import *; x = deprecated_object()``)
* ``from`` imports (``from module import deprecated_object``)
* Any syntax that indirectly triggers a call to the function. For example,
  if the ``__add__`` method of a class ``C`` is deprecated, then
  the code ``C() + C()`` should trigger a diagnostic. Similarly, if the
  setter of a property is marked deprecated, attempts to set the property
  should trigger a diagnostic.

If a method is marked with the :ref:`@override decorator <override>`
and the base class method it overrides is deprecated, the type checker should
produce a diagnostic.

There are additional scenarios where deprecations could come into play.
For example, an object may implement a :class:`typing.Protocol`, but one
of the methods required for protocol compliance is deprecated.
As scenarios such as this one appear complex and relatively unlikely to come up in practice,
type checkers are not mandated to detect them.

Example
^^^^^^^

As an example, consider this library stub named ``library.pyi``:

.. code-block:: python

   from warnings import deprecated

   @deprecated("Use Spam instead")
   class Ham: ...

   @deprecated("It is pining for the fiords")
   def norwegian_blue(x: int) -> int: ...

   @overload
   @deprecated("Only str will be allowed")
   def foo(x: int) -> str: ...
   @overload
   def foo(x: str) -> str: ...

   class Spam:
       @deprecated("There is enough spam in the world")
       def __add__(self, other: object) -> object: ...

       @property
       @deprecated("All spam will be equally greasy")
       def greasy(self) -> float: ...

       @property
       def shape(self) -> str: ...
       @shape.setter
       @deprecated("Shapes are becoming immutable")
       def shape(self, value: str) -> None: ...

Here is how type checkers should handle usage of this library:

.. code-block:: python

   from library import Ham  # error: Use of deprecated class Ham. Use Spam instead.

   import library

   library.norwegian_blue(1)  # error: Use of deprecated function norwegian_blue. It is pining for the fiords.
   map(library.norwegian_blue, [1, 2, 3])  # error: Use of deprecated function norwegian_blue. It is pining for the fiords.

   library.foo(1)  # error: Use of deprecated overload for foo. Only str will be allowed.
   library.foo("x")  # no error

   ham = Ham()  # no error (already reported above)

   spam = library.Spam()
   spam + 1  # error: Use of deprecated method Spam.__add__. There is enough spam in the world.
   spam.greasy  # error: Use of deprecated property Spam.greasy. All spam will be equally greasy.
   spam.shape  # no error
   spam.shape = "cube"  # error: Use of deprecated property setter Spam.shape. Shapes are becoming immutable.

The exact wording of the diagnostics is up to the type checker and is not part
of the specification.

Type checker behavior
^^^^^^^^^^^^^^^^^^^^^

It is unspecified exactly how type checkers should present deprecation
diagnostics to their users. However, some users (e.g., application developers
targeting only a specific version of Python) may not care about deprecations,
while others (e.g., library developers who want their library to remain
compatible with future versions of Python) would want to catch any use of
deprecated functionality in their CI pipeline. Therefore, it is recommended
that type checkers provide configuration options that cover both use cases.
As with any other type checker error, it is also possible to ignore deprecations
using ``# type: ignore`` comments.

.. _`disjoint-base`:

``@disjoint_base``
------------------

(Originally specified in :pep:`800`.)

The ``@typing.disjoint_base`` decorator may be used to mark a nominal class as
a disjoint base. It may only be used on nominal classes, including ``NamedTuple``
definitions; it is a type checker error to use the decorator on a function,
``TypedDict`` definition, or ``Protocol`` definition.

We define two properties on (nominal) classes: a class may or may not *be* a
disjoint base, and every class must *have* a valid disjoint base.

A nominal class is a disjoint base if it is decorated with ``@typing.disjoint_base``,
or if it contains a non-empty ``__slots__`` definition.
This includes classes that have ``__slots__`` because of the ``@dataclass(slots=True)`` decorator or
because of the use of the ``dataclass_transform`` mechanism to add slots.
The universal base class, ``object``, is also a disjoint base.

To determine a class's disjoint base, we look at all of its base classes to
determine a set of candidate disjoint bases. For each base
that is itself a disjoint base, the candidate is the base itself; otherwise,
it is the base's disjoint base. If the candidate set contains
a single disjoint base, that is the class's disjoint base. If there are multiple
candidates, but one of them is a subclass of all other candidates,
that class is the disjoint base. If no such candidate exists, the class does not
have a valid disjoint base, and therefore cannot exist.

Type checkers must check for a valid disjoint base when checking class definitions,
and emit a diagnostic if they encounter a class
definition that lacks a valid disjoint base. Type checkers may also use the disjoint
base mechanism to determine whether types are disjoint,
for example when checking whether a type narrowing construct like ``isinstance()``
results in an unreachable branch.

Example::

    from typing import disjoint_base, assert_never

    @disjoint_base
    class Disjoint1:
        pass

    @disjoint_base
    class Disjoint2:
        pass

    @disjoint_base
    class DisjointChild(Disjoint1):
        pass

    class C1:  # disjoint base is `object`
        pass

    # OK: candidate disjoint bases are `Disjoint1` and `object`, and `Disjoint1` is a subclass of `object`.
    class C2(Disjoint1, C1):  # disjoint base is `Disjoint1`
        pass

    # OK: candidate disjoint bases are `DisjointChild` and `Disjoint1`, and `DisjointChild` is a subclass of `Disjoint1`.
    class C3(DisjointChild, Disjoint1):  # disjoint base is `DisjointChild`
        pass

    # error: candidate disjoint bases are `Disjoint1` and `Disjoint2`, but neither is a subclass of the other
    class C4(Disjoint1, Disjoint2):
        pass

    def narrower(obj: Disjoint1) -> None:
        if isinstance(obj, Disjoint2):
            assert_never(obj)  # OK: child class of `Disjoint1` and `Disjoint2` cannot exist
        if isinstance(obj, C1):
            reveal_type(obj)  # Shows a non-empty type, e.g. `Disjoint1 & C1`
